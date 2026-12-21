import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:latlong2/latlong.dart';

/// A GeoJSON polygon or multipolygon, including any interior holes.
class GisFeature {
  const GisFeature({
    required this.id,
    required this.name,
    required this.nameAr,
    required this.kind,
    required this.source,
    required this.license,
    required this.polygons,
  });

  final String id, name, nameAr, kind, source, license;
  final List<List<List<LatLng>>> polygons;

  Iterable<LatLng> get outlinePoints =>
      polygons.expand((polygon) => polygon.first);

  bool contains(LatLng point) => polygons.any(
    (polygon) =>
        _inside(point, polygon.first) &&
        !polygon.skip(1).any((hole) => _inside(point, hole)),
  );

  static bool _inside(LatLng point, List<LatLng> ring) {
    var inside = false;
    for (var i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      final a = ring[i], b = ring[j];
      if ((a.latitude > point.latitude) != (b.latitude > point.latitude) &&
          point.longitude <
              (b.longitude - a.longitude) *
                      (point.latitude - a.latitude) /
                      (b.latitude - a.latitude) +
                  a.longitude) {
        inside = !inside;
      }
    }
    return inside;
  }

  factory GisFeature.fromGeoJson(Map<String, dynamic> feature) {
    final properties = feature['properties'] as Map<String, dynamic>;
    final geometry = feature['geometry'] as Map<String, dynamic>;
    final coordinates = geometry['coordinates'] as List;
    final List polygons = switch (geometry['type']) {
      'Polygon' => [coordinates],
      'MultiPolygon' => coordinates,
      _ => throw const FormatException('Expected polygon geometry'),
    };
    return GisFeature(
      id: properties['id'] as String,
      name: properties['name'] as String,
      nameAr: properties['nameAr'] as String,
      kind: properties['kind'] as String,
      source: properties['source'] as String,
      license: properties['license'] as String,
      polygons: [
        for (final polygon in polygons)
          [
            for (final ring in polygon as List)
              [
                for (final coordinate in ring as List)
                  LatLng(
                    (coordinate[1] as num).toDouble(),
                    (coordinate[0] as num).toDouble(),
                  ),
              ],
          ],
      ],
    );
  }
}

class JordanGis {
  JordanGis._();
  static List<GisFeature> features = const [];

  static Future<void> load() async {
    final data =
        jsonDecode(
              await rootBundle.loadString('assets/data/jordan_gis.geojson'),
            )
            as Map<String, dynamic>;
    features = (data['features'] as List)
        .cast<Map<String, dynamic>>()
        .map(GisFeature.fromGeoJson)
        .toList(growable: false);
  }

  static List<GisFeature> get governorates =>
      features.where((f) => f.kind == 'governorate').toList(growable: false);
  static List<GisFeature> get heritage =>
      features.where((f) => f.kind == 'heritage').toList(growable: false);

  static String normalizeName(String name) => name
      .toLowerCase()
      .replaceAll(RegExp('[^a-z]'), '')
      .replaceFirst('tafilah', 'tafileh');

  static double distanceKm(LatLng a, LatLng b) => const Distance()(a, b) / 1000;
}
