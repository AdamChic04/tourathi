import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:latlong2/latlong.dart';

/// A reviewed destination point and its navigation evidence.
class DestinationLocation {
  const DestinationLocation({
    required this.status,
    this.governorate,
    this.point,
    this.pointKind,
    this.sourceUrl,
    this.mapsUrl,
  });

  final String status;
  final String? governorate;
  final LatLng? point;
  final String? pointKind;
  final String? sourceUrl;
  final Uri? mapsUrl;

  /// Only a specific Google Maps listing can be opened from the catalog.
  bool get hasSpecificListing =>
      status == 'matched' &&
      mapsUrl != null &&
      mapsUrl!.path.startsWith('/maps/place/') &&
      RegExp(r'!(1s|16s|19s)').hasMatch(mapsUrl.toString());

  /// Owner-reviewed coordinates, or a building outline checked in
  /// OpenStreetMap, open a direct point on Google Maps.
  /// They do not establish that a specific Google business listing was matched.
  bool get hasReviewedPoint {
    final p = point;
    final url = mapsUrl;
    if (!{'user_supplied', 'open_map_point'}.contains(status) ||
        p == null ||
        url == null ||
        url.path != '/maps/search/' ||
        url.queryParameters['api'] != '1') {
      return false;
    }
    final parts = (url.queryParameters['query'] ?? '').split(',');
    if (parts.length != 2) return false;
    final lat = double.tryParse(parts[0].trim());
    final lon = double.tryParse(parts[1].trim());
    return lat != null &&
        lon != null &&
        p.latitude.isFinite &&
        p.longitude.isFinite &&
        p.latitude >= 29 &&
        p.latitude <= 34 &&
        p.longitude >= 34 &&
        p.longitude <= 40 &&
        (lat - p.latitude).abs() < 0.000001 &&
        (lon - p.longitude).abs() < 0.000001;
  }

  bool get navigable =>
      point != null &&
      governorate != null &&
      (hasSpecificListing || hasReviewedPoint);
}

class LocationAuditRepository {
  LocationAuditRepository._();
  static Map<String, DestinationLocation> _entries = {};
  static Set<String> _publishedIds = {};

  static bool isPublished(String id) => _publishedIds.contains(id);

  static Future<void> load({
    AssetBundle? bundle,
    Iterable<String>? publishedIds,
  }) async {
    final data =
        jsonDecode(
              await (bundle ?? rootBundle).loadString(
                'assets/data/tourathi_location_audit.json',
              ),
            )
            as Map<String, dynamic>;
    final rows = data['places'] as Map<String, dynamic>;
    if (publishedIds != null) {
      _publishedIds = Set<String>.of(publishedIds);
    } else {
      final catalog =
          jsonDecode(
                await (bundle ?? rootBundle).loadString(
                  'assets/data/tourathi_curated_destinations.json',
                ),
              )
              as Map<String, dynamic>;
      _publishedIds = {
        for (final row in catalog['places'] as List<dynamic>)
          (row as Map<String, dynamic>)['id'] as String,
      };
    }
    _entries = {
      for (final entry in rows.entries)
        entry.key: _fromRecord(entry.value as Map<String, dynamic>),
    };
  }

  static DestinationLocation _fromRecord(Map<String, dynamic> row) {
    final lat = (row['latitude'] as num?)?.toDouble();
    final lon = (row['longitude'] as num?)?.toDouble();
    final url = Uri.tryParse(row['google_maps_url'] as String? ?? '');
    return DestinationLocation(
      status: row['status'] as String? ?? 'unresolved',
      governorate: row['governorate'] as String?,
      point: lat != null && lon != null ? LatLng(lat, lon) : null,
      pointKind: row['point_kind'] as String?,
      sourceUrl: row['source_url'] as String?,
      mapsUrl:
          url != null && url.scheme == 'https' && url.host == 'www.google.com'
              ? url
              : null,
    );
  }

  static DestinationLocation? forId(String id) => _entries[id];
}
