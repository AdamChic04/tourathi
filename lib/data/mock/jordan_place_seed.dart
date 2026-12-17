import 'dart:async';
import 'dart:convert';

import 'package:flutter/services.dart';

import '../models/models.dart';

/// Loads the bundled OpenStreetMap-derived directory as the app's offline
/// catalog. The source JSON remains intact in [Place.sourceData].
class JordanPlaceSeed {
  JordanPlaceSeed._();

  static const assetPath = 'assets/data/jordan_osm_open_directory.json';
  static List<Place> _offlinePlaces = const [];
  static int? _declaredRecordCount;
  static List<Place>? _remotePlaces;
  static Set<String> _hiddenPlaceIds = const {};
  static Future<void>? _loadFuture;

  static Future<void> loadBundledPlaces({AssetBundle? bundle}) {
    return _loadFuture ??= _readBundledPlaces(bundle ?? rootBundle);
  }

  static Future<void> _readBundledPlaces(AssetBundle bundle) async {
    final decoded = jsonDecode(await bundle.loadString(assetPath));
    if (decoded is! Map<String, dynamic> || decoded['places'] is! List) {
      throw const FormatException(
        'Jordan directory JSON has an invalid schema.',
      );
    }
    final rows = decoded['places'] as List<dynamic>;
    final places = rows
        .whereType<Map<String, dynamic>>()
        .map(Place.fromOpenStreetMapRecord)
        .toList(growable: false);
    final expectedCount = decoded['record_count'];
    if (places.isEmpty ||
        (expectedCount is int && places.length != expectedCount)) {
      throw FormatException(
        'Jordan directory count mismatch: expected $expectedCount, loaded ${places.length}.',
      );
    }
    _offlinePlaces = List<Place>.unmodifiable(places);
    _declaredRecordCount = expectedCount is int ? expectedCount : places.length;
  }

  static List<Place> get offlinePlaces => _offlinePlaces;
  static int? get bundledRecordCount => _declaredRecordCount;
  static List<Place> get places => List<Place>.unmodifiable(
    (_remotePlaces ?? _offlinePlaces).where((p) => !_hiddenPlaceIds.contains(p.id)),
  );

  /// Explicitly unpublished IDs are excluded even from bundled fallback data.
  static void setHiddenPlaceIds(Iterable<String> ids) {
    _hiddenPlaceIds = Set<String>.unmodifiable(ids);
  }

  /// Overlays remote rows only when their stable IDs exist in the bundled
  /// directory. Partial or legacy backend results cannot add duplicates or
  /// hide offline records.
  static void setRemotePlaces(List<Place> records) {
    if (records.isEmpty || _offlinePlaces.isEmpty) return;
    final remoteById = {for (final place in records) place.id: place};
    _remotePlaces = List<Place>.unmodifiable([
      for (final fallback in _offlinePlaces)
        remoteById[fallback.id] ?? fallback,
    ]);
  }

  static List<String> get categories =>
      places.map((place) => place.category).toSet().toList()..sort();
}
