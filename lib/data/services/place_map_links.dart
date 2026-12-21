import '../models/models.dart';
import '../models/place_visit_facts.dart';
import '../repositories/location_audit_repository.dart';
import '../repositories/place_visit_facts_repository.dart';
import '../../features/map/map_point_repository.dart';

/// Navigation links use reviewed points or specific Google place listings.
class PlaceMapLinks {
  PlaceMapLinks._();

  static String? query(Place place, {PlaceVisitFacts? research}) {
    if (!LocationAuditRepository.isPublished(place.id)) return null;
    final audit = LocationAuditRepository.forId(place.id);
    if (audit != null) {
      if (!audit.navigable) return null;
      final pin = MapPointRepository.forPlace(place);
      final point = pin?.point ?? audit.point!;
      return '${point.latitude},${point.longitude}';
    }
    final facts = research ?? PlaceVisitFactsRepository.forId(place.id);
    if (facts?.hasSourcedCoordinates == true &&
        facts?.gpsPrecision == 'site_point') {
      return '${facts!.gpsLat},${facts.gpsLon}';
    }
    return null;
  }

  static Uri? search(Place place, {PlaceVisitFacts? research}) {
    final audit = LocationAuditRepository.forId(place.id);
    if (!LocationAuditRepository.isPublished(place.id) ||
        audit == null ||
        !audit.navigable) {
      return null;
    }
    final pin = MapPointRepository.forPlace(place);
    // A user-adjusted pin should open directions to that exact point.
    if (pin?.isUser == true) return directions(place, research: research);
    return audit.mapsUrl;
  }

  static Uri? directions(Place place, {PlaceVisitFacts? research}) {
    final point = query(place, research: research);
    if (point == null) return null;
    final pin = MapPointRepository.forPlace(place);
    final listing = LocationAuditRepository.forId(place.id)?.mapsUrl;
    final placeId =
        pin?.isUser == true
            ? null
            : RegExp(
              r'!19s(ChI[A-Za-z0-9_-]+)',
            ).firstMatch(listing.toString())?.group(1);
    return Uri.https('www.google.com', '/maps/dir/', {
      'api': '1',
      'destination': point,
      if (placeId != null) 'destination_place_id': placeId,
    });
  }

  static Uri? dayRoute(List<Place> places) {
    if (places.length < 2) return null;
    final points = places.map(query).toList();
    if (points.any((point) => point == null)) return null;
    return Uri.https('www.google.com', '/maps/dir/', {
      'api': '1',
      'origin': points.first!,
      'destination': points.last!,
      if (points.length > 2)
        'waypoints': points.sublist(1, points.length - 1).join('|'),
      'travelmode': 'driving',
    });
  }
}
