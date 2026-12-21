import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/food/food_discovery_catalog.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/data/models/models.dart';
import 'package:tourathi/features/food/food_screen.dart';

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    await JordanPlaceSeed.loadBundledPlaces();
  });

  test('Food discovery uses mapped food and culture records', () {
    final food = FoodDiscoveryCatalog.experiences(
      JordanPlaceSeed.offlinePlaces,
    );
    expect(food.length, greaterThan(0));
    expect(food.map((place) => place.id).toSet().length, food.length);
    expect(
      food.every(
        (place) =>
            place.category == 'food' ||
            (place.sourceData['categories'] as List<dynamic>).any(
              (category) =>
                  category.startsWith('shop:') ||
                  category == 'amenity:marketplace' ||
                  category == 'amenity:arts_centre',
            ) ||
            place.sourceData['record_type'] == 'experience',
      ),
      isTrue,
    );
    expect(
      food.any((place) => place.sourceData['record_type'] == 'restaurant'),
      isTrue,
    );
    expect(FoodDiscoveryCatalog.governorates(food), isNotEmpty);
    expect(FoodDiscoveryCatalog.dishes.length, 6);
  });

  test(
    'Mapped food filters recognize cultural venues, governorates and Arabic search',
    () {
      final places = JordanPlaceSeed.offlinePlaces;
      final cultural = FoodDiscoveryCatalog.filter(
        places: places,
        kind: FoodExperienceKind.workshops,
      );
      expect(cultural, isNotEmpty);
      expect(
        cultural.every(
          (place) => (place.sourceData['categories'] as List<dynamic>).every(
            (category) => !category.startsWith('place:'),
          ),
        ),
        isTrue,
      );
      expect(
        cultural.any(
          (place) => place.sourceData['record_type'] == 'experience',
        ),
        isTrue,
      );
      expect(
        FoodDiscoveryCatalog.availableKinds(places),
        isNot(contains(FoodExperienceKind.villages)),
      );
      expect(
        FoodDiscoveryCatalog.availableKinds([
          ...places,
          Place.fromOpenStreetMapRecord({
            'id': 'fixture-farm',
            'name_en': 'Test farm',
            'categories': ['shop:farm'],
            'tourism_category': 'food_drink',
          }),
        ]),
        contains(FoodExperienceKind.farms),
      );

      final madaba = FoodDiscoveryCatalog.filter(
        places: places,
        governorate: 'Madaba',
      );
      expect(madaba, isNotEmpty);
      expect(
        madaba.every((p) => p.location.startsWith('Madaba Governorate')),
        isTrue,
      );

      final arabicRecord = FoodDiscoveryCatalog.experiences(
        places,
      ).firstWhere((p) => p.nameAr.isNotEmpty && p.nameAr != p.name);
      final arabicSearch = FoodDiscoveryCatalog.filter(
        places: places,
        query: arabicRecord.nameAr,
      );
      expect(arabicSearch.map((p) => p.id), contains(arabicRecord.id));

      final noMatch = FoodDiscoveryCatalog.filter(
        places: places,
        query: 'Not a restaurant',
      );
      expect(noMatch, isEmpty);
    },
  );

  testWidgets('Food page shows dishes and imported catalog experiences', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(900, 1500);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: FoodScreen()),
      ),
    );
    await tester.pump();

    expect(find.byKey(const Key('food_page_title')), findsOneWidget);
    expect(find.text('Taste of Jordan'), findsOneWidget);
    final foodCount =
        FoodDiscoveryCatalog.experiences(JordanPlaceSeed.places).length;
    expect(find.text('$foodCount experiences'), findsOneWidget);
    expect(find.byKey(const Key('food_dishes_list')), findsOneWidget);
    expect(find.byKey(const Key('food_search')), findsOneWidget);
    expect(find.text('$foodCount places to explore'), findsOneWidget);
    await tester.pumpWidget(const SizedBox.shrink());
  });

  testWidgets('Food search narrows results and reset restores the catalog', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(900, 1500);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: FoodScreen()),
      ),
    );
    await tester.pump();

    final foodRecords = FoodDiscoveryCatalog.experiences(
      JordanPlaceSeed.places,
    );
    final uniqueRecord = foodRecords.firstWhere(
      (place) =>
          foodRecords.where((other) => other.name == place.name).length == 1,
    );
    final expectedMatches =
        FoodDiscoveryCatalog.filter(
          places: foodRecords,
          query: uniqueRecord.name,
        ).length;
    await tester.enterText(
      find.byKey(const Key('food_search')),
      uniqueRecord.name,
    );
    await tester.pump();
    expect(
      find.text(
        '$expectedMatches ${expectedMatches == 1 ? 'place' : 'places'} to explore',
      ),
      findsOneWidget,
    );

    await tester.enterText(
      find.byKey(const Key('food_search')),
      'No matching place',
    );
    await tester.pump();
    expect(find.text('0 places to explore'), findsOneWidget);
    expect(find.byKey(const Key('food_empty')), findsWidgets);

    await tester.tap(find.byKey(const Key('food_reset_filters')));
    await tester.pump();
    expect(
      find.text('${foodRecords.length} places to explore'),
      findsOneWidget,
    );
    await tester.pumpWidget(const SizedBox.shrink());
  });
}
