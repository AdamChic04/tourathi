import '../models/models.dart';
import '../models/place_visit_facts.dart';
import '../repositories/place_visit_facts_repository.dart';

/// Open real Google Maps searches without guessing coordinates.
///
/// For most destinations our catalog has a name and governorate, not a
/// verified visitor entrance. Named search avoids claiming a precise pin.
class PlaceMapLinks {
  PlaceMapLinks._();

  static String query(Place place, {PlaceVisitFacts? research}) {
    final facts = research ?? PlaceVisitFactsRepository.forId(place.id);
    if (facts?.hasSourcedCoordinates == true &&
        facts?.gpsPrecision == 'site_point') {
      return '${facts!.gpsLat},${facts.gpsLon}';
    }
    return '${place.name}, ${place.location}';
  }

  static Uri search(Place place, {PlaceVisitFacts? research}) => Uri.https(
    'www.google.com',
    '/maps/search/',
    {'api': '1', 'query': query(place, research: research)},
  );

  static Uri directions(Place place, {PlaceVisitFacts? research}) => Uri.https(
    'www.google.com',
    '/maps/dir/',
    {'api': '1', 'destination': query(place, research: research)},
  );

  /// Opens an ordered, real navigation route for the day's suggested stops.
  /// Maps resolves travel distance and time live; the app does not fabricate
  /// road distances from straight-line coordinates.
  static Uri dayRoute(List<Place> places) {
    if (places.isEmpty) return Uri.https('www.google.com', '/maps');
    final origin = '${places.first.name}, ${places.first.location}';
    final destination = '${places.last.name}, ${places.last.location}';
    final middle =
        places.length > 2
            ? places
                .skip(1)
                .take(places.length - 2)
                .map((place) => '${place.name}, ${place.location}')
                .join('|')
            : null;
    return Uri.https('www.google.com', '/maps/dir/', {
      'api': '1',
      'origin': origin,
      'destination': destination,
      if (middle != null) 'waypoints': middle,
      'travelmode': 'driving',
    });
  }
}
