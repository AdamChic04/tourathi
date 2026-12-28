import 'dart:async';
import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:latlong2/latlong.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../data/models/models.dart';

/// How much of a reconstruction rests on evidence.
enum ArConfidence { measured, mixed, hypothetical }

/// One file of a downloadable model package.
class ArPackageFile {
  const ArPackageFile(this.name, this.bytes, this.sha256);
  final String name;
  final int bytes;
  final String sha256;
}

/// An AR monument. It refers to a TouRathi destination by [placeId] and keeps
/// only what AR adds, so destination records are never duplicated.
class ArExperience {
  ArExperience._(this.json)
    : id = json['id'] as String,
      placeId = json['placeId'] as String,
      alsoAt = ((json['alsoAt'] as List?) ?? const []).cast<String>(),
      position = LatLng(
        (json['latitude'] as num).toDouble(),
        (json['longitude'] as num).toDouble(),
      ),
      alertRadius = (json['alertRadius'] as num? ?? 200).toDouble(),
      tracking = json['tracking'] as String,
      version = (json['model'] as Map)['version'] as int,
      location = (json['package'] as Map)['location'] as String,
      confidence = ArConfidence.values.byName(json['confidence'] as String),
      files = [
        for (final e
            in ((json['package'] as Map)['files'] as Map? ?? const {}).entries)
          ArPackageFile(
            e.key as String,
            (e.value as Map)['bytes'] as int,
            (e.value as Map)['sha256'] as String,
          ),
      ];

  /// Throws when a required field is missing or unusable.
  factory ArExperience.fromJson(Map<String, dynamic> json) {
    final item = ArExperience._(json);
    final slug = RegExp(r'^[a-z0-9]+(-[a-z0-9]+)*$');
    final fileName = RegExp(r'^[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)+$');
    final model = json['model'] as Map;
    final needed = [
      model['file'],
      if (model['texture'] != null) model['texture'],
      if ((json['calibration'] as Map?)?['landmarksFile'] != null)
        (json['calibration'] as Map)['landmarksFile'],
    ];
    final names = {for (final f in item.files) f.name};
    if (!slug.hasMatch(item.id) ||
        !const {
          'guided_columns',
          'facade_recognition',
        }.contains(item.tracking) ||
        item.name(false).isEmpty ||
        item.confidenceNote(false).isEmpty ||
        (json['sources'] as List).isEmpty ||
        !needed.every((n) => n is String && fileName.hasMatch(n)) ||
        !item.files.every(
          (f) =>
              fileName.hasMatch(f.name) &&
              f.bytes > 0 &&
              RegExp(r'^[0-9a-f]{64}$').hasMatch(f.sha256),
        ) ||
        (!item.bundled &&
            (Uri.parse(item.location).scheme != 'https' ||
                !names.containsAll(needed)))) {
      throw const FormatException('Unusable AR experience');
    }
    return item;
  }

  final Map<String, dynamic> json;
  final String id, placeId, tracking, location;

  /// Other destinations in the app where the same monument stands.
  final List<String> alsoAt;
  final LatLng position;
  final double alertRadius;
  final int version;
  final ArConfidence confidence;
  final List<ArPackageFile> files;

  /// A shipped map is required for visitor-facing automatic alignment.
  bool get hasAutomaticMap =>
      (json['calibration'] as Map?)?['landmarksFile'] is String;

  bool get bundled => location.startsWith('assets/');
  int get downloadBytes => files.fold(0, (sum, f) => sum + f.bytes);

  String name(bool ar) => _text(json['name'], ar);
  String period(bool ar) => _text(json['period'], ar);
  String summary(bool ar) => _text(json['summary'], ar);
  String confidenceNote(bool ar) => _text(json['confidenceNote'], ar);

  /// Says what the guess is about, where the general label would mislead.
  String confidenceLabel(bool ar) => _text(json['confidenceLabel'], ar);
  String viewingHint(bool ar) => _text((json['viewing'] as Map?)?['hint'], ar);

  /// Empty for an entry that does not say it.
  String governorate(bool ar) => switch (json['governorate']) {
    "Ma'an" => Place.regionLabel('Ma’an', ar),
    'Tafilah' => Place.regionLabel('Tafileh', ar),
    final String name => Place.regionLabel(name, ar),
    _ => '',
  };

  static String _text(Object? value, bool ar) {
    if (value is! Map) return '';
    final wanted = value[ar ? 'ar' : 'en'];
    return (wanted is String && wanted.isNotEmpty ? wanted : value['en'] ?? '')
        as String;
  }

  double metresFrom(LatLng from) => const Distance().distance(from, position);
}

/// The monuments that can be seen in AR.
class ArCatalog {
  ArCatalog._();

  static const asset = 'assets/ar/catalog.json';
  static final _list = ValueNotifier<List<ArExperience>>(const []);
  static Future<List<ArExperience>>? _bundled;
  static bool _complete = false;
  static DateTime? _asked;

  /// Changes when the list has been read and again when the database adds to it.
  static ValueListenable<List<ArExperience>> get list => _list;
  static List<ArExperience> get items => _list.value;

  @visibleForTesting
  static DateTime Function() clock = DateTime.now;

  @visibleForTesting
  static void reset() {
    _list.value = const [];
    _bundled = null;
    _complete = false;
    _asked = null;
  }

  static List<ArExperience> forPlace(String placeId) =>
      items
          .where((e) => e.placeId == placeId || e.alsoAt.contains(placeId))
          .toList();
  static ArExperience? byId(String? id) =>
      items.where((e) => e.id == id).firstOrNull;

  /// Returns as soon as the built-in monuments are known. Any published in the
  /// database follow through [list], so nobody waits for the network.
  static Future<List<ArExperience>> load({
    Future<List<Map<String, dynamic>>> Function()? remote,
  }) async {
    final bundled = await (_bundled ??= _readBundled());
    unawaited(_refresh(bundled, remote ?? _fetchPublished));
    return items;
  }

  static Future<List<ArExperience>> _readBundled() async {
    try {
      final root = jsonDecode(await rootBundle.loadString(asset)) as Map;
      return _list.value = parse(root['experiences'] as List);
    } catch (_) {
      _bundled = null;
      rethrow;
    }
  }

  static Future<void> _refresh(
    List<ArExperience> bundled,
    Future<List<Map<String, dynamic>>> Function() remote,
  ) async {
    final now = clock();
    final last = _asked;
    if (_complete ||
        last != null && now.difference(last) < const Duration(minutes: 5)) {
      return;
    }
    _asked = now;
    try {
      final merged = merge(bundled, parse(await remote()));
      _complete = true;
      if (!listEquals(merged, _list.value)) _list.value = merged;
    } catch (_) {
      // Offline, or the table is not set up yet. Built-in monuments still work.
    }
  }

  static Future<List<Map<String, dynamic>>> _fetchPublished() async {
    final rows = await Supabase.instance.client
        .from('ar_experiences')
        .select('id,place_id,definition')
        .timeout(const Duration(seconds: 8));
    return [
      for (final row in rows)
        {
          ...(row['definition'] as Map).cast<String, dynamic>(),
          'id': row['id'],
          'placeId': row['place_id'],
        },
    ];
  }

  /// Skips entries this version of the app cannot use.
  static List<ArExperience> parse(List<dynamic> entries) {
    final result = <ArExperience>[];
    for (final entry in entries) {
      try {
        final map = (entry as Map).cast<String, dynamic>();
        if (map['published'] != false) result.add(ArExperience.fromJson(map));
      } catch (_) {
        continue;
      }
    }
    return result;
  }

  /// A database entry replaces a built-in one only with a newer model.
  static List<ArExperience> merge(
    List<ArExperience> bundled,
    List<ArExperience> remote,
  ) {
    final byId = {for (final e in bundled) e.id: e};
    for (final e in remote) {
      final known = byId[e.id];
      if (known == null || e.version > known.version) byId[e.id] = e;
    }
    return byId.values.toList();
  }

  /// The closest monument whose viewing area contains [from], allowing for a
  /// realistic phone error.
  static ArExperience? near(LatLng from, List<ArExperience> items) {
    final inside =
        items.where((e) => e.metresFrom(from) <= e.alertRadius + 50).toList()
          ..sort((a, b) => a.metresFrom(from).compareTo(b.metresFrom(from)));
    return inside.firstOrNull;
  }
}

/// Arabic texts use one kind of digits, also for numbers the app works out.
String arabicDigits(String text) => text
    .replaceAllMapped(RegExp(r'(?<=[0-9٠-٩])\.(?=[0-9٠-٩])'), (_) => '٫')
    .replaceAllMapped(
      RegExp('[0-9]'),
      (m) => String.fromCharCode(m[0]!.codeUnitAt(0) - 0x30 + 0x660),
    );

String arDistance(double metres, bool ar) {
  if (metres < 950) {
    final m = math.max(10, (metres / 10).round() * 10);
    return ar ? arabicDigits('$m م') : '$m m';
  }
  final km =
      metres < 9500
          ? (metres / 1000).toStringAsFixed(1)
          : (metres / 1000).round();
  return ar ? arabicDigits('$km كم') : '$km km';
}
