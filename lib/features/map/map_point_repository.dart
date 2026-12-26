import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:latlong2/latlong.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../data/models/models.dart';
import '../../data/repositories/location_audit_repository.dart';
import '../../data/repositories/place_visit_facts_repository.dart';
import 'jordan_gis.dart';

class MapPin {
  const MapPin(
    this.point, {
    this.isArea = false,
    this.isUser = false,
    this.sourceUrl,
  });
  final LatLng point;
  final bool isArea;
  final bool isUser;
  final String? sourceUrl;
}

/// Keeps approximate governorate references distinct from destination pins.
class MapPointRepository {
  MapPointRepository._();
  static Map<String, dynamic> _places = {};
  static Map<String, dynamic> _researched = {};
  static final Map<String, MapPin> _userPins = {};
  static const _storageKey = 'tourathi.map.pins.v1';

  static Future<void> load() async {
    final data =
        jsonDecode(
              await rootBundle.loadString(
                'assets/data/tourathi_map_points.json',
              ),
            )
            as Map<String, dynamic>;
    _places = Map<String, dynamic>.from(data['places'] as Map);
    _researched = Map<String, dynamic>.from(
      jsonDecode(
            await rootBundle.loadString(
              'assets/data/tourathi_researched_coordinates.json',
            ),
          )
          as Map,
    );
  }

  static Future<void> restoreUserPins() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString(_storageKey);
    if (raw == null) return;
    try {
      final data = jsonDecode(raw);
      if (data is! Map<String, dynamic>) return;
      for (final entry in data.entries) {
        final p = entry.value;
        if (p is! List || p.length < 2 || p[0] is! num || p[1] is! num) {
          continue;
        }
        final lat = (p[0] as num).toDouble(), lon = (p[1] as num).toDouble();
        if (_valid(lat, lon) &&
            _inAssignedGovernorate(entry.key, LatLng(lat, lon)))
          _userPins[entry.key] = MapPin(LatLng(lat, lon), isUser: true);
      }
    } catch (_) {}
  }

  static bool _valid(double? lat, double? lon) =>
      lat != null &&
      lon != null &&
      lat.isFinite &&
      lon.isFinite &&
      lat >= 29 &&
      lat <= 34 &&
      lon >= 34 &&
      lon <= 40;

  /// Returns a destination reference only when a site coordinate is available.
  /// Governorate centroids are never used as destination locations.
  static MapPin? forPlace(Place place, {Place? fallback}) {
    final audit = LocationAuditRepository.forId(place.id);
    if (audit != null &&
        (!audit.navigable || !LocationAuditRepository.isPublished(place.id))) {
      return null;
    }
    final user = _userPins[place.id];
    if (user != null) return user;
    if (audit != null) {
      return MapPin(audit.point!, sourceUrl: audit.sourceUrl);
    }
    final fact = PlaceVisitFactsRepository.forId(place.id);
    if (fact?.hasSourcedCoordinates == true &&
        fact?.gpsPrecision == 'site_point' &&
        _valid(fact!.gpsLat, fact.gpsLon)) {
      return MapPin(
        LatLng(fact.gpsLat!, fact.gpsLon!),
        sourceUrl: fact.gpsSourceUrl,
      );
    }
    for (final entry in [_places[place.id], _researched[place.id]]) {
      if (entry is! Map) continue;
      final lat = (entry['latitude'] as num?)?.toDouble();
      final lon = (entry['longitude'] as num?)?.toDouble();
      if (_valid(lat, lon)) {
        return MapPin(
          LatLng(lat!, lon!),
          sourceUrl: entry['source_url'] as String?,
        );
      }
    }
    for (final candidate in [place, if (fallback != null) fallback]) {
      if (!_valid(candidate.latitude, candidate.longitude)) continue;
      final coords = candidate.sourceData['coordinates'];
      final precision = coords is Map ? '${coords['precision']}' : '';
      if (precision.isNotEmpty && !precision.toLowerCase().contains('area')) {
        return MapPin(
          LatLng(candidate.latitude!, candidate.longitude!),
          sourceUrl: coords is Map ? coords['source_url'] as String? : null,
        );
      }
    }
    return null;
  }

  static bool _inAssignedGovernorate(String id, LatLng point) {
    final region = LocationAuditRepository.forId(id)?.governorate;
    if (region == null || JordanGis.governorates.isEmpty) return true;
    return JordanGis.governorates.any(
      (feature) =>
          JordanGis.normalizeName(feature.name) ==
              JordanGis.normalizeName(region) &&
          feature.contains(point),
    );
  }

  static Future<void> setUserPin(String id, LatLng point) async {
    if (!_valid(point.latitude, point.longitude))
      throw ArgumentError('Point outside Jordan map bounds');
    if (!_inAssignedGovernorate(id, point)) {
      throw ArgumentError('Point outside the destination governorate');
    }
    _userPins[id] = MapPin(point, isUser: true);
    await _save();
  }

  static Future<void> removeUserPin(String id) async {
    _userPins.remove(id);
    await _save();
  }

  static Future<void> _save() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(
      _storageKey,
      jsonEncode({
        for (final entry in _userPins.entries)
          entry.key: [entry.value.point.latitude, entry.value.point.longitude],
      }),
    );
  }
}
