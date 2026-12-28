import 'dart:async';
import 'dart:convert';

import 'package:flutter/services.dart';

import '../models/models.dart';
import '../repositories/location_audit_repository.dart';
import '../../features/map/map_point_repository.dart';

/// Loads the bundled OpenStreetMap-derived directory as the app's offline
/// catalog. The source JSON remains intact in [Place.sourceData].
class JordanPlaceSeed {
  JordanPlaceSeed._();

  static const assetPath = 'assets/data/jordan_osm_open_directory.json';
  static const curatedAssetPath =
      'assets/data/tourathi_curated_destinations.json';
  static List<Place> _offlinePlaces = const [];
  static List<Place> _curatedPlaces = const [];
  static Map<String, Map<String, dynamic>> _curatedRecords = const {};
  static int? _declaredRecordCount;
  static List<Place>? _remotePlaces;
  static Set<String> _hiddenPlaceIds = const {};
  static Future<void>? _loadFuture;

  static Future<void> loadBundledPlaces({AssetBundle? bundle}) {
    return _loadFuture ??= _readBundledPlaces(bundle ?? rootBundle).catchError((
      Object error,
      StackTrace stackTrace,
    ) {
      // A transient asset failure must not poison all later attempts.
      _loadFuture = null;
      Error.throwWithStackTrace(error, stackTrace);
    });
  }

  static Future<void> _readBundledPlaces(AssetBundle bundle) async {
    // Start independent asset requests together, especially on Flutter web.
    final assets = await Future.wait([
      bundle.loadString(assetPath),
      bundle.loadString(curatedAssetPath),
    ]);
    final decoded = jsonDecode(assets[0]);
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
    final curated = jsonDecode(assets[1]);
    if (curated is! Map<String, dynamic> || curated['places'] is! List) {
      throw const FormatException(
        'Curated destinations have an invalid schema.',
      );
    }
    final selected = (curated['places'] as List<dynamic>)
        .whereType<Map<String, dynamic>>()
        .map(Place.fromOpenStreetMapRecord)
        .toList(growable: false);
    if (selected.length != curated['record_count'] ||
        selected.map((p) => p.id).toSet().length != selected.length) {
      throw const FormatException(
        'Curated destination count or IDs are invalid.',
      );
    }
    await Future.wait([
      LocationAuditRepository.load(
        bundle: bundle,
        publishedIds: selected.map((place) => place.id),
      ),
      MapPointRepository.load(),
    ]);
    _offlinePlaces = List<Place>.unmodifiable(places);
    _declaredRecordCount = expectedCount is int ? expectedCount : places.length;
    _curatedPlaces = List<Place>.unmodifiable(selected);
    _curatedRecords = {for (final p in selected) p.id: p.sourceData};
  }

  /// The bundled record of a published place.
  static Map<String, dynamic>? curatedRecord(String id) => _curatedRecords[id];

  static Set<String> get bundledIds => _curatedRecords.keys.toSet();

  static List<Place> get offlinePlaces => _offlinePlaces;
  static int? get bundledRecordCount => _declaredRecordCount;

  /// The curated catalog powers public screens. The original directory remains
  /// available as offlinePlaces for research and future corrections.
  static List<Place> get places {
    final fallback = {for (final p in _curatedPlaces) p.id: p};
    return List<Place>.unmodifiable(
      (_remotePlaces ?? _curatedPlaces).where(
        (p) =>
            !_hiddenPlaceIds.contains(p.id) &&
            LocationAuditRepository.forId(p.id)?.navigable == true &&
            MapPointRepository.forPlace(p, fallback: fallback[p.id]) != null,
      ),
    );
  }

  /// Explicitly unpublished IDs are excluded even from bundled fallback data.
  static void setHiddenPlaceIds(Iterable<String> ids) {
    _hiddenPlaceIds = Set<String>.unmodifiable(ids);
  }

  /// Overlays remote rows only when their stable IDs exist in the curated
  /// catalog. Partial backend results cannot add duplicates or hide destinations.
  static void setRemotePlaces(List<Place> records) {
    if (records.isEmpty || _curatedPlaces.isEmpty) return;
    final remoteById = {for (final place in records) place.id: place};
    _remotePlaces = List<Place>.unmodifiable([
      for (final fallback in _curatedPlaces)
        if (remoteById[fallback.id] case final remote?)
          _overlay(fallback, remote)
        else
          fallback,
    ]);
  }

  /// Keep the curated geographic evidence and classification when a backend
  /// supplies a newer display name or description.
  static Place _overlay(Place curated, Place remote) => Place(
    id: curated.id,
    name: remote.name,
    nameAr: remote.nameAr,
    description:
        remote.description.isEmpty ? curated.description : remote.description,
    descriptionAr:
        remote.descriptionAr.isEmpty
            ? curated.descriptionAr
            : remote.descriptionAr,
    location: curated.location,
    locationAr: curated.locationAr,
    rating: remote.rating,
    imageUrl: curated.imageUrl.isEmpty ? remote.imageUrl : curated.imageUrl,
    category: curated.category,
    discoveryTier: curated.discoveryTier,
    sourceUrl: curated.sourceUrl,
    sourceData: curated.sourceData,
    latitude: curated.latitude,
    longitude: curated.longitude,
  );

  static List<String> get categories =>
      places.map((place) => place.category).toSet().toList()..sort();
}
