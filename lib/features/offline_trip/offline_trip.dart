import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:latlong2/latlong.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../ai_planner/saved_plans_store.dart';
import '../map/map_point_repository.dart';

/// One turn: "Turn left onto King's Highway", and how far to the next one.
class OfflineStep {
  const OfflineStep(this.type, this.modifier, this.road, this.metres);
  final String type, modifier, road;
  final double metres;

  String text(bool ar) {
    final onto =
        road.isEmpty ? '' : (ar ? ' إلى $road' : tr(' onto {0}', [road]));
    if (type == 'arrive')
      return ar ? 'وصلت إلى المحطة' : tr('Arrive at the stop');
    if (type == 'depart') {
      return road.isEmpty
          ? (ar ? 'ابدأ القيادة' : tr('Start driving'))
          : (ar ? 'ابدأ على $road' : tr('Start on {0}', [road]));
    }
    if (type == 'roundabout' || type == 'rotary') {
      return ar
          ? 'ادخل الدوار ثم اخرج$onto'
          : tr('At the roundabout, exit{0}', [onto]);
    }
    return (ar
            ? switch (modifier) {
              'left' => 'انعطف يسارًا',
              'right' => 'انعطف يمينًا',
              'slight left' => 'اتجه قليلًا يسارًا',
              'slight right' => 'اتجه قليلًا يمينًا',
              'sharp left' => 'انعطف بحدة يسارًا',
              'sharp right' => 'انعطف بحدة يمينًا',
              'uturn' => 'استدر للخلف',
              _ => 'تابع السير',
            }
            : switch (modifier) {
              'left' => tr('Turn left'),
              'right' => tr('Turn right'),
              'slight left' => tr('Keep left'),
              'slight right' => tr('Keep right'),
              'sharp left' => tr('Turn sharply left'),
              'sharp right' => tr('Turn sharply right'),
              'uturn' => tr('Make a U-turn'),
              _ => tr('Continue'),
            }) +
        onto;
  }

  List<Object> toJson() => [type, modifier, road, metres.round()];
  factory OfflineStep.fromJson(List<dynamic> j) => OfflineStep(
    j[0] as String,
    j[1] as String,
    j[2] as String,
    (j[3] as num).toDouble(),
  );
}

class OfflineDay {
  const OfflineDay({
    required this.stops,
    this.line = const [],
    this.legs = const [],
    this.metres = 0,
    this.seconds = 0,
  });

  /// Place IDs that have a position, in order.
  final List<String> stops;
  final List<LatLng> line;

  /// The turns from each stop to the next.
  final List<List<OfflineStep>> legs;
  final double metres, seconds;
  bool get hasRoute => line.length > 1;

  Map<String, dynamic> toJson() => {
    'stops': stops,
    'line': [
      for (final p in line)
        [
          double.parse(p.latitude.toStringAsFixed(5)),
          double.parse(p.longitude.toStringAsFixed(5)),
        ],
    ],
    'legs': [
      for (final l in legs) [for (final s in l) s.toJson()],
    ],
    'metres': metres.round(),
    'seconds': seconds.round(),
  };

  factory OfflineDay.fromJson(Map<String, dynamic> j) => OfflineDay(
    stops: List<String>.from(j['stops'] as List),
    line: [
      for (final p in j['line'] as List)
        LatLng((p[0] as num).toDouble(), (p[1] as num).toDouble()),
    ],
    legs: [
      for (final l in j['legs'] as List)
        [for (final s in l as List) OfflineStep.fromJson(s as List)],
    ],
    metres: (j['metres'] as num).toDouble(),
    seconds: (j['seconds'] as num).toDouble(),
  );
}

class OfflineTrip {
  const OfflineTrip(this.planId, this.savedOn, this.days);
  final String planId;
  final DateTime savedOn;
  final List<OfflineDay> days;

  Map<String, dynamic> toJson() => {
    'plan': planId,
    'saved': savedOn.toIso8601String(),
    'days': [for (final d in days) d.toJson()],
  };
  factory OfflineTrip.fromJson(Map<String, dynamic> j) =>
      OfflineTrip(j['plan'] as String, DateTime.parse(j['saved'] as String), [
        for (final d in j['days'] as List)
          OfflineDay.fromJson(d as Map<String, dynamic>),
      ]);
}

/// Keeps the roads and turns of a saved plan on the phone. Places, photos, hours
/// and phone numbers are already part of the app.
class OfflineTripStore {
  const OfflineTripStore({this.client});
  final http.Client? client;
  static const _base = String.fromEnvironment(
    'OSRM_BASE_URL',
    defaultValue: 'https://router.project-osrm.org',
  );

  static String _key(String planId) =>
      'tourathi.offline_trip.v1.${SignInGate.userId ?? 'guest'}.$planId';

  static Future<OfflineTrip?> load(String planId) async {
    try {
      final raw = (await SharedPreferences.getInstance()).getString(
        _key(planId),
      );
      return raw == null
          ? null
          : OfflineTrip.fromJson(jsonDecode(raw) as Map<String, dynamic>);
    } catch (_) {
      return null;
    }
  }

  static Future<void> remove(String planId) async =>
      (await SharedPreferences.getInstance()).remove(_key(planId));

  static LatLng? positionOf(String placeId) {
    final place =
        JordanPlaceSeed.places.where((p) => p.id == placeId).firstOrNull;
    return place == null ? null : MapPointRepository.forPlace(place)?.point;
  }

  /// Downloads the roads of every day. A day whose road can't be found is still
  /// saved with its stops, so nothing of the plan is lost.
  Future<OfflineTrip> save(SavedPlanRecord plan) async {
    final days = <OfflineDay>[];
    var asked = 0, failed = 0;
    for (final day in plan.days) {
      final stops = [
        for (final id in day.placeIds)
          if (positionOf(id) != null) id,
      ];
      if (stops.length < 2) {
        days.add(OfflineDay(stops: stops));
        continue;
      }
      asked++;
      try {
        days.add(await _route(stops));
      } catch (_) {
        failed++;
        days.add(OfflineDay(stops: stops));
      }
    }
    if (asked > 0 && failed == asked) throw StateError('No roads downloaded');
    final trip = OfflineTrip(plan.id, DateTime.now(), days);
    final ok = await (await SharedPreferences.getInstance()).setString(
      _key(plan.id),
      jsonEncode(trip.toJson()),
    );
    if (!ok) throw StateError('Could not store the trip');
    return trip;
  }

  Future<OfflineDay> _route(List<String> stops) async {
    final points = [for (final id in stops) positionOf(id)!];
    final where = points.map((p) => '${p.longitude},${p.latitude}').join(';');
    final uri = Uri.parse('$_base/route/v1/driving/$where').replace(
      queryParameters: const {
        'geometries': 'geojson',
        'overview': 'full',
        'steps': 'true',
      },
    );
    final answer = await (client?.get(uri) ?? http.get(uri)).timeout(
      const Duration(seconds: 30),
    );
    if (answer.statusCode != 200) throw StateError('No route');
    return parseRoute(
      stops,
      jsonDecode(utf8.decode(answer.bodyBytes)) as Map<String, dynamic>,
    );
  }

  static OfflineDay parseRoute(List<String> stops, Map<String, dynamic> json) {
    final route = (json['routes'] as List).first as Map<String, dynamic>;
    final line = [
      for (final c in route['geometry']['coordinates'] as List)
        LatLng((c[1] as num).toDouble(), (c[0] as num).toDouble()),
    ];
    return OfflineDay(
      stops: stops,
      line: simplify(line),
      metres: (route['distance'] as num).toDouble(),
      seconds: (route['duration'] as num).toDouble(),
      legs: [
        for (final leg in route['legs'] as List)
          [
            for (final s in leg['steps'] as List)
              // Name changes on a straight road are noise while driving.
              if (!(s['maneuver']['type'] == 'new name' ||
                  (s['maneuver']['type'] == 'notification')))
                OfflineStep(
                  s['maneuver']['type'] as String? ?? '',
                  s['maneuver']['modifier'] as String? ?? '',
                  s['name'] as String? ?? '',
                  (s['distance'] as num).toDouble(),
                ),
          ],
      ],
    );
  }

  /// Fewer points for the same shape: drops those within about 25 metres of the
  /// line between their neighbours.
  static List<LatLng> simplify(List<LatLng> line, {double tolerance = .00022}) {
    if (line.length < 3) return line;
    final keep =
        List.filled(line.length, false)
          ..[0] = true
          ..[line.length - 1] = true;
    final open = [(0, line.length - 1)];
    while (open.isNotEmpty) {
      final (a, b) = open.removeLast();
      var far = 0.0, at = -1;
      final ax = line[a].longitude, ay = line[a].latitude;
      final dx = line[b].longitude - ax, dy = line[b].latitude - ay;
      final length = dx * dx + dy * dy;
      for (var i = a + 1; i < b; i++) {
        final px = line[i].longitude - ax, py = line[i].latitude - ay;
        final t =
            length == 0 ? 0.0 : ((px * dx + py * dy) / length).clamp(0.0, 1.0);
        final ex = px - t * dx, ey = py - t * dy;
        final d = ex * ex + ey * ey;
        if (d > far) {
          far = d;
          at = i;
        }
      }
      if (at > 0 && far > tolerance * tolerance) {
        keep[at] = true;
        open
          ..add((a, at))
          ..add((at, b));
      }
    }
    return [
      for (final (i, p) in line.indexed)
        if (keep[i]) p,
    ];
  }
}
