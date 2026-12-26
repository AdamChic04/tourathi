import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:latlong2/latlong.dart';

class MapRoute {
  const MapRoute(this.points, this.distanceMeters, this.durationSeconds);
  final List<LatLng> points;
  final double distanceMeters;
  final double durationSeconds;
}

/// Requests a driving preview from Mapbox or an OSRM-compatible server.
class MapRoutingService {
  const MapRoutingService({
    this.mapboxToken = const String.fromEnvironment('MAPBOX_ACCESS_TOKEN'),
    this.osrmBase = const String.fromEnvironment(
      'OSRM_BASE_URL',
      defaultValue: 'https://router.project-osrm.org',
    ),
    this.client,
  });

  final String mapboxToken;
  final String osrmBase;
  final http.Client? client;

  Future<MapRoute> driving(List<LatLng> points) async {
    if (points.length < 2 || points.length > 25) {
      throw ArgumentError('A route requires 2–25 stops.');
    }
    if (points.any((p) => !_validCoordinate(p.latitude, p.longitude))) {
      throw ArgumentError('Route coordinates must be finite and in range.');
    }
    final coordinates = points
        .map((p) => '${p.longitude},${p.latitude}')
        .join(';');
    final parameters = {
      'geometries': 'geojson',
      'overview': 'full',
      'steps': 'false',
    };
    final uri =
        mapboxToken.startsWith('pk.')
            ? Uri.https(
              'api.mapbox.com',
              '/directions/v5/mapbox/driving/$coordinates',
              {...parameters, 'access_token': mapboxToken},
            )
            : Uri.parse(
              '${osrmBase.replaceFirst(RegExp(r'/+$'), '')}/route/v1/driving/$coordinates',
            ).replace(queryParameters: parameters);
    final response = await (client?.get(uri) ?? http.get(uri)).timeout(
      const Duration(seconds: 25),
    );
    if (response.statusCode != 200) throw StateError('Directions unavailable.');
    try {
      final json = jsonDecode(response.body);
      if (json is! Map || (json['code'] != null && json['code'] != 'Ok')) {
        throw StateError('Directions unavailable.');
      }
      final routes = json['routes'];
      if (routes is! List || routes.isEmpty || routes.first is! Map) {
        throw StateError('No route found.');
      }
      final route = routes.first as Map;
      final geometry = route['geometry'];
      final coordinates = geometry is Map ? geometry['coordinates'] : null;
      final distance = route['distance'];
      final duration = route['duration'];
      if (coordinates is! List ||
          coordinates.length < 2 ||
          distance is! num ||
          duration is! num ||
          !distance.isFinite ||
          !duration.isFinite ||
          distance < 0 ||
          duration < 0) {
        throw StateError('Invalid route data.');
      }
      final line = <LatLng>[];
      for (final coordinate in coordinates) {
        if (coordinate is! List ||
            coordinate.length < 2 ||
            coordinate[0] is! num ||
            coordinate[1] is! num) {
          throw StateError('Invalid route geometry.');
        }
        final lon = (coordinate[0] as num).toDouble();
        final lat = (coordinate[1] as num).toDouble();
        if (!_validCoordinate(lat, lon)) {
          throw StateError('Invalid route geometry.');
        }
        line.add(LatLng(lat, lon));
      }
      return MapRoute(line, distance.toDouble(), duration.toDouble());
    } on FormatException {
      throw StateError('Invalid route data.');
    }
  }

  static bool _validCoordinate(double lat, double lon) =>
      lat.isFinite &&
      lon.isFinite &&
      lat >= -90 &&
      lat <= 90 &&
      lon >= -180 &&
      lon <= 180;
}
