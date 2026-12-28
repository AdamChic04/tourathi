import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:latlong2/latlong.dart';

String? _name(Map<String, dynamic> j, bool ar) =>
    (ar ? j['ar'] ?? j['en'] : j['en'] ?? j['ar']) as String?;

/// A named point from OpenStreetMap: a fuel station, viewpoint, tomb, peak…
class MapSpot {
  const MapSpot(this.kind, this._raw, this.at);
  final String kind;
  final Map<String, dynamic> _raw;
  final LatLng at;
  String? name(bool ar) => _name(_raw, ar);
  int get town => (_raw['town'] as num?)?.toInt() ?? 0;
  String? get hours => _raw['hours'] as String?;

  factory MapSpot.fromJson(Map<String, dynamic> j, [String kind = '']) =>
      MapSpot(
        j['kind'] as String? ?? kind,
        j,
        LatLng((j['lat'] as num).toDouble(), (j['lon'] as num).toDouble()),
      );
}

class RoadTrip {
  const RoadTrip(this.id, this._raw, this.towns, this.stops);
  final String id;
  final Map<String, dynamic> _raw;
  final List<MapSpot> towns, stops;
  String title(bool ar) => _name(_raw, ar)!;
}

class TrailArea {
  const TrailArea(
    this.id,
    this._raw,
    this.south,
    this.west,
    this.north,
    this.east,
    this.lines,
    this.points,
  );
  final String id;
  final Map<String, dynamic> _raw;
  final double south, west, north, east;

  /// 0 path, 1 track, 2 road.
  final List<(int, List<LatLng>)> lines;
  final List<MapSpot> points;
  String title(bool ar) => _name(_raw, ar)!;
  bool contains(LatLng p) =>
      p.latitude >= south &&
      p.latitude <= north &&
      p.longitude >= west &&
      p.longitude <= east;
}

/// Files that come with the app, so they work without internet.
class TravelData {
  TravelData._();
  static final _files = <String, Future<Map<String, dynamic>>>{};

  static Future<Map<String, dynamic>> _file(String name) =>
      _files[name] ??= rootBundle
          .loadString('assets/data/$name.json')
          .then((s) => jsonDecode(s) as Map<String, dynamic>)
          .catchError((Object e, StackTrace s) {
            _files.remove(name);
            return Future<Map<String, dynamic>>.error(e, s);
          });

  static List<Map<String, dynamic>> _rows(Object? list) =>
      (list as List).cast<Map<String, dynamic>>();

  static Future<List<RoadTrip>> roads() async => [
    for (final r in _rows((await _file('road_trips'))['roads']))
      RoadTrip(
        r['id'] as String,
        r,
        [for (final t in _rows(r['towns'])) MapSpot.fromJson(t, 'town')],
        [for (final s in _rows(r['stops'])) MapSpot.fromJson(s)],
      ),
  ];

  static Future<List<MapSpot>> cashMachines() async => [
    for (final p in _rows((await _file('cash_machines'))['places']))
      MapSpot.fromJson(p, 'atm'),
  ];

  static Future<List<TrailArea>> trails() async => [
    for (final a in _rows((await _file('trail_maps'))['areas']))
      TrailArea(
        a['id'] as String,
        a,
        (a['box'][0] as num).toDouble(),
        (a['box'][1] as num).toDouble(),
        (a['box'][2] as num).toDouble(),
        (a['box'][3] as num).toDouble(),
        [
          for (final l in a['lines'] as List)
            (
              l[0] as int,
              [
                for (var i = 0; i + 1 < (l[1] as List).length; i += 2)
                  LatLng(
                    (l[1][i] as num).toDouble(),
                    (l[1][i + 1] as num).toDouble(),
                  ),
              ],
            ),
        ],
        [for (final p in _rows(a['points'])) MapSpot.fromJson(p)],
      ),
  ];

  /// 'paved' or 'rough', and how far the mapped road is from the pin.
  static Future<(String, int)?> access(String placeId) async {
    final row = (await _file('place_access'))['places'][placeId];
    return row == null
        ? null
        : (row['road'] as String, (row['metres'] as num).toInt());
  }
}
