import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:latlong2/latlong.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/services/place_search.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/map/jordan_gis.dart';
import 'package:tourathi/features/map/map_point_repository.dart';
import 'package:tourathi/features/map/map_routing_service.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('Search normalizes Arabic marks, hamza and whitespace', () {
    expect(
      matchesPlaceSearch(
        'إِرْبِد  القديمة',
        normalizePlaceSearch('اربـد القديمة'),
      ),
      isTrue,
    );
    expect(
      matchesPlaceSearch('PETRA', normalizePlaceSearch(' petra ')),
      isTrue,
    );
    expect(matchesPlaceSearch('البترا', normalizePlaceSearch('جرش')), isFalse);
  });

  test('Malformed saved pins do not prevent restoring valid pins', () async {
    await JordanPlaceSeed.loadBundledPlaces();
    await MapPointRepository.load();
    await JordanGis.load();
    final place = JordanPlaceSeed.places.first;
    final point = MapPointRepository.forPlace(place)!.point;
    SharedPreferences.setMockInitialValues({
      'tourathi.map.pins.v1': jsonEncode({
        'bad': [],
        'also-bad': 'invalid',
        place.id: [point.latitude, point.longitude],
      }),
    });
    await MapPointRepository.restoreUserPins();
    expect(MapPointRepository.forPlace(place)!.isUser, isTrue);
    await MapPointRepository.removeUserPin(place.id);
  });

  test('Invalid route data is rejected before it reaches the map', () async {
    const stops = [LatLng(31.95, 35.93), LatLng(31.96, 35.94)];
    for (final body in [
      'not json',
      '{"code":"NoRoute","routes":[]}',
      '{"routes":[{"distance":-1,"duration":10,"geometry":{"coordinates":[[35,31],[36,32]]}}]}',
      '{"routes":[{"distance":1,"duration":10,"geometry":{"coordinates":[[35,31],[999,32]]}}]}',
      '{"routes":[{"distance":1,"duration":10,"geometry":{"coordinates":[[35,31],[]]}}]}',
    ]) {
      final service = MapRoutingService(
        mapboxToken: '',
        client: MockClient((_) async => http.Response(body, 200)),
      );
      await expectLater(service.driving(stops), throwsStateError);
    }
  });

  test('Invalid input does not make a routing request', () async {
    var requested = false;
    final service = MapRoutingService(
      mapboxToken: '',
      client: MockClient((_) async {
        requested = true;
        return http.Response('', 500);
      }),
    );
    await expectLater(
      service.driving([const LatLng(31, 35), const LatLng(double.nan, 35)]),
      throwsArgumentError,
    );
    expect(requested, isFalse);
  });
}
