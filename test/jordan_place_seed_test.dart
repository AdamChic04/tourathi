import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    await JordanPlaceSeed.loadBundledPlaces();
  });

  test('loads all unique source-linked locations from the bundled dataset', () {
    final places = JordanPlaceSeed.offlinePlaces;
    expect(places, hasLength(JordanPlaceSeed.bundledRecordCount));
    expect(
      places.map((place) => place.id).toSet(),
      hasLength(JordanPlaceSeed.bundledRecordCount),
    );
    expect(
      places.any((place) => place.name.toLowerCase().contains('neighborhood')),
      isFalse,
    );
    expect(
      places.every(
        (place) =>
            place.sourceData['categories'] is List &&
            (place.sourceData['categories'] as List).isNotEmpty,
      ),
      isTrue,
      reason: 'Every row must match at least one tourist-scope OSM tag.',
    );
    expect(
      places.every(
        (place) =>
            place.sourceUrl?.startsWith('https://') == true ||
            (place.sourceData['description_source_urls'] is List &&
                (place.sourceData['description_source_urls'] as List)
                    .isNotEmpty),
      ),
      isTrue,
    );
    expect(
      places.every((place) => place.sourceData['source_ids'] is List),
      isTrue,
    );
    expect(
      places.every((place) => place.sourceData['source_ids'] is List),
      isTrue,
    );
    final placesWithImages = places.where((place) => place.imageUrl.isNotEmpty);
    expect(placesWithImages, isNotEmpty);
    expect(
      placesWithImages.every(
        (place) =>
            place.imageUrl.startsWith('assets/images/places/') &&
            place.sourceData['image_attribution_file'] != null,
      ),
      isTrue,
      reason: 'Every assigned photo must have a bundled attribution manifest.',
    );
    for (final governorate in [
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
    ]) {
      expect(
        places.any((place) => place.location.contains(governorate)),
        isTrue,
        reason: 'Missing $governorate',
      );
    }
  });

  test('preserves mapped coordinates without inventing prices or reviews', () {
    for (final place in JordanPlaceSeed.offlinePlaces) {
      expect(place.rating, 0);
      expect(place.visitingHours, isNull);
      expect(place.entryFee, isNull);
      expect(place.distance, isNull);
      expect(place.price, isNull);
      expect(place.latitude, place.sourceData['coordinates']?['latitude']);
      expect(place.longitude, place.sourceData['coordinates']?['longitude']);
    }
  });

  test(
    'every destination has an Arabic display label with honest provenance',
    () {
      final places = JordanPlaceSeed.offlinePlaces;
      final provisional = places.where(
        (place) =>
            place.sourceData['name_ar_status'] ==
            'provisional_arabic_display_label',
      );
      expect(places.every((place) => place.hasArabicDisplayName), isTrue);
      expect(provisional, isNotEmpty);
      expect(provisional.length, lessThan(places.length));
      expect(
        provisional.every((place) => !place.hasVerifiedArabicName),
        isTrue,
      );
      expect(
        places
            .where((place) => !provisional.contains(place))
            .every((place) => place.hasVerifiedArabicName),
        isTrue,
      );
      expect(
        places.every(
          (place) => RegExp(r'[\u0600-\u06FF]').hasMatch(place.nameAr),
        ),
        isTrue,
        reason:
            'Arabic mode should show Arabic-script labels throughout the directory.',
      );
    },
  );
}
