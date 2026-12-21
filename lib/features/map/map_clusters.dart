import 'dart:math' as math;

import 'package:latlong2/latlong.dart';

/// Groups nearby markers in Web Mercator pixels at the current zoom level.
class MapClusters {
  const MapClusters._();

  static List<List<T>> group<T>(
    Iterable<T> items,
    LatLng Function(T) point,
    int zoom,
  ) {
    if (zoom >= 16) {
      final exact = <(double, double), List<T>>{};
      for (final item in items) {
        final p = point(item);
        (exact[(p.latitude, p.longitude)] ??= []).add(item);
      }
      return exact.values.toList(growable: false);
    }
    final cells = <(int, int), List<T>>{};
    final worldSize = 256.0 * math.pow(2, zoom);
    for (final item in items) {
      final p = point(item);
      final lat = p.latitude.clamp(-85.0511, 85.0511) * math.pi / 180;
      final x = (p.longitude + 180) / 360 * worldSize;
      final y =
          (1 - math.log(math.tan(lat) + 1 / math.cos(lat)) / math.pi) /
          2 *
          worldSize;
      final key = ((x / 52).floor(), (y / 52).floor());
      (cells[key] ??= []).add(item);
    }
    return cells.values.toList(growable: false);
  }

  static LatLng center(Iterable<LatLng> points) {
    var lat = 0.0, lon = 0.0, count = 0;
    for (final point in points) {
      lat += point.latitude;
      lon += point.longitude;
      count++;
    }
    if (count == 0) throw ArgumentError('At least one point is required');
    return LatLng(lat / count, lon / count);
  }
}
