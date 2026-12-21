import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/data/repositories/location_audit_repository.dart';
import 'package:tourathi/data/services/place_map_links.dart';
import 'package:tourathi/features/map/map_point_repository.dart';

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    await JordanPlaceSeed.loadBundledPlaces();
  });

  test(
    'Public catalog contains curated destinations across all governorates',
    () {
      final places = JordanPlaceSeed.places;
      expect(places, isNotEmpty);
      expect(JordanPlaceSeed.offlinePlaces, hasLength(126));
      expect(places, hasLength(126));
      expect(places.map((p) => p.id).toSet(), hasLength(places.length));
      expect(
        places.map((p) => p.sourceData['governorate']).toSet(),
        containsAll([
          'Amman',
          'Balqa',
          'Zarqa',
          'Irbid',
          'Jerash',
          'Ajloun',
          'Mafraq',
          'Madaba',
          'Karak',
          'Tafileh',
          'Ma’an',
          'Aqaba',
        ]),
      );
      expect(
        places.every((p) => MapPointRepository.forPlace(p) != null),
        isTrue,
      );
      expect(
        places.every((p) => {'famous', 'local'}.contains(p.discoveryTier)),
        isTrue,
      );
      expect(
        places.where(
          (p) => LocationAuditRepository.forId(p.id)!.hasSpecificListing,
        ),
        hasLength(55),
      );
      expect(
        places.where(
          (p) => LocationAuditRepository.forId(p.id)!.hasReviewedPoint,
        ),
        hasLength(71),
      );
      expect(
        places
            .firstWhere((p) => p.id == 'maan-petra')
            .sourceData['governorate'],
        'Ma’an',
      );
      expect(places.any((p) => p.id == 'wikidata-Q3196178'), isFalse);
      expect(places.any((p) => p.id == 'amman-iraq-al-amir'), isTrue);
      expect(places.any((p) => p.id == 'mafraq-dayr-al-kahf'), isTrue);
      final jerash = places.firstWhere((p) => p.id == 'jerash-roman-city');
      expect(
        PlaceMapLinks.directions(
          jerash,
        )!.queryParameters['destination_place_id'],
        'ChIJdcyOWEiAHBURnmYZrOmPvMM',
      );
      final listingKeys = <String>{};
      for (final place in places) {
        final audit = LocationAuditRepository.forId(place.id)!;
        final url = PlaceMapLinks.search(place)!;
        expect(audit.navigable, isTrue, reason: place.id);
        if (audit.hasReviewedPoint) {
          expect(url.path, '/maps/search/', reason: place.id);
          expect(PlaceMapLinks.directions(place), isNotNull, reason: place.id);
          continue;
        }
        expect(url.path, startsWith('/maps/place/'), reason: place.id);
        final key = RegExp(r'!1s([^!]+)').firstMatch(url.toString())?.group(1);
        expect(key, isNotNull, reason: place.id);
        expect(
          listingKeys.add(key!),
          isTrue,
          reason: 'Duplicate listing: ${place.id}',
        );
        expect(audit.hasSpecificListing, isTrue, reason: place.id);
        expect(
          audit.mapsUrl!.path,
          startsWith('/maps/place/'),
          reason: place.id,
        );
      }
    },
  );
  test(
    'Every original record has an audit and pending records cannot navigate',
    () async {
      final data =
          jsonDecode(
                await rootBundle.loadString(
                  'assets/data/tourathi_location_audit.json',
                ),
              )
              as Map<String, dynamic>;
      final records = data['places'] as Map<String, dynamic>;
      for (final place in JordanPlaceSeed.offlinePlaces) {
        expect(records.containsKey(place.id), isTrue, reason: place.id);
        final audit = LocationAuditRepository.forId(place.id)!;
        if (!LocationAuditRepository.isPublished(place.id)) {
          expect(PlaceMapLinks.search(place), isNull, reason: place.id);
          expect(PlaceMapLinks.directions(place), isNull, reason: place.id);
        }
        if (audit.navigable && LocationAuditRepository.isPublished(place.id)) {
          expect(audit.mapsUrl!.host, 'www.google.com', reason: place.id);
          expect(
            audit.hasSpecificListing || audit.hasReviewedPoint,
            isTrue,
            reason: place.id,
          );
          expect(audit.governorate, isNotNull, reason: place.id);
        } else {
          expect(MapPointRepository.forPlace(place), isNull, reason: place.id);
        }
      }
      expect(LocationAuditRepository.forId('maan-petra')!.governorate, 'Ma’an');
      expect(
        LocationAuditRepository.forId('zarqa-qasr-kharana')!.governorate,
        'Amman',
      );
      expect(
        LocationAuditRepository.forId('madaba-umm-ar-rasas')!.governorate,
        'Amman',
      );
    },
  );
}
