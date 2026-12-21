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
    final json = jsonDecode(response.body) as Map<String, dynamic>;
    final routes = json['routes'] as List;
    if (routes.isEmpty) throw StateError('No route found.');
    final route = routes.first as Map<String, dynamic>;
    final geometry = route['geometry'] as Map<String, dynamic>;
    final line =
        (geometry['coordinates'] as List)
            .map(
              (p) => LatLng((p[1] as num).toDouble(), (p[0] as num).toDouble()),
            )
            .toList();
    if (line.length < 2) throw StateError('Invalid route geometry.');
    return MapRoute(
      line,
      (route['distance'] as num).toDouble(),
      (route['duration'] as num).toDouble(),
    );
  }
}
