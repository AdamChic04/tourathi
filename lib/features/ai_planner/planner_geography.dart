import 'package:latlong2/latlong.dart';

import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../map/jordan_gis.dart';
import '../map/map_point_repository.dart';

/// Geographic estimates for planning. Area-only pins are deliberately excluded.
class PlannerGeography {
  const PlannerGeography._();

  static LatLng? point(Place place) {
    final fallback =
        JordanPlaceSeed.offlinePlaces
            .where((p) => p.id == place.id)
            .firstOrNull;
    final pin = MapPointRepository.forPlace(place, fallback: fallback);
    return pin == null || pin.isArea ? null : pin.point;
  }

  static LatLng? namedStart(String name) {
    if (name.startsWith('GPS:')) {
      final parts = name.substring(4).split(',');
      if (parts.length != 2) return null;
      final lat = double.tryParse(parts[0]), lon = double.tryParse(parts[1]);
      if (lat == null ||
          lon == null ||
          !lat.isFinite ||
          !lon.isFinite ||
          lat.abs() > 90 ||
          lon.abs() > 180) {
        return null;
      }
      return LatLng(lat, lon);
    }
    final query = JordanGis.normalizeName(name);
    final arabic = name.contains(RegExp(r'[\u0600-\u06ff]'));
    if (query.isEmpty && !arabic) return null;
    final matches =
        JordanPlaceSeed.places
            .where(
              (p) =>
                  (query.isNotEmpty &&
                      JordanGis.normalizeName(p.name) == query) ||
                  (arabic && p.nameAr.trim() == name.trim()),
            )
            .toList();
    return matches.length == 1 ? point(matches.first) : null;
  }

  /// Nearest-neighbor ordering within a day. Unmapped stops retain their order
  /// at the end, and no distances are invented for them.
  static List<Place> order(List<Place> places, {LatLng? start}) {
    final mapped = <Place>[], unknown = <Place>[];
    for (final p in places) {
      (point(p) == null ? unknown : mapped).add(p);
    }
    final ordered = <Place>[];
    var current = start;
    while (mapped.isNotEmpty) {
      var best = 0;
      if (current != null) {
        var distance = double.infinity;
        for (var i = 0; i < mapped.length; i++) {
          final d = JordanGis.distanceKm(current, point(mapped[i])!);
          if (d < distance) {
            best = i;
            distance = d;
          }
        }
      }
      final next = mapped.removeAt(best);
      ordered.add(next);
      current = point(next);
    }
    return [...ordered, ...unknown];
  }

  static double straightLineKm(List<Place> places) {
    var total = 0.0;
    for (var i = 1; i < places.length; i++) {
      final a = point(places[i - 1]), b = point(places[i]);
      if (a != null && b != null) total += JordanGis.distanceKm(a, b);
    }
    return total;
  }
}
