import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/data/models/models.dart';
import 'package:tourathi/data/models/place_visit_facts.dart';
import 'package:tourathi/data/services/place_map_links.dart';
import 'package:tourathi/features/home/home_screen.dart';
import 'package:tourathi/features/explore/explore_screen.dart';

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    await JordanPlaceSeed.loadBundledPlaces();
  });

  test('partial Supabase results never hide bundled locations or pictures', () {
    final first = JordanPlaceSeed.places.first;
    final remote = Place(
      id: first.id,
      name: 'Updated in database',
      nameAr: first.nameAr,
      description: first.description,
      descriptionAr: first.descriptionAr,
      location: first.location,
      locationAr: first.locationAr,
      imageUrl: first.imageUrl,
      rating: 0,
      category: first.category,
    );
    final before = JordanPlaceSeed.places.map((p) => p.id).toSet();
    JordanPlaceSeed.setRemotePlaces([remote]);
    expect(JordanPlaceSeed.places, isNotEmpty);
    expect(JordanPlaceSeed.places.first.name, 'Updated in database');
    expect(
      JordanPlaceSeed.places.map((p) => p.id).toSet(),
      before,
    );
    expect(
      JordanPlaceSeed.places.map((p) => p.id).toSet().length,
      JordanPlaceSeed.places.length,
    );
    JordanPlaceSeed.setRemotePlaces(JordanPlaceSeed.offlinePlaces);
  });

  test('Explicitly hidden destinations stay out of bundled fallback', () {
    final first = JordanPlaceSeed.places.first;
    final visibleCount = JordanPlaceSeed.places.length;
    JordanPlaceSeed.setHiddenPlaceIds([first.id]);
    addTearDown(() => JordanPlaceSeed.setHiddenPlaceIds([]));
    expect(JordanPlaceSeed.places.any((p) => p.id == first.id), isFalse);
    expect(JordanPlaceSeed.places.length, visibleCount - 1);
    JordanPlaceSeed.setHiddenPlaceIds([]);
    expect(JordanPlaceSeed.places.any((p) => p.id == first.id), isTrue);
  });

  test(
    'Google Maps opens a specific reviewed location and rejects pending records',
    () {
      final place = JordanPlaceSeed.places.firstWhere(
        (p) => p.id == 'maan-petra',
      );
      final url = PlaceMapLinks.search(place)!;
      expect(url.host, 'www.google.com');
      expect(url.path, contains('/maps/place/'));
      expect(
        PlaceMapLinks.directions(place)!.queryParameters['destination'],
        contains('30.328'),
      );
      final pending = Place(
        id: 'test-unpublished-destination',
        name: 'Historic As-Salt',
        nameAr: 'السلط',
        description: '',
        descriptionAr: '',
        location: 'Balqa',
        locationAr: 'البلقاء',
        imageUrl: '',
        rating: 0,
        category: 'heritage',
      );
      expect(PlaceMapLinks.search(pending), isNull);
      expect(PlaceMapLinks.directions(pending), isNull);
    },
  );

  test('area coordinates cannot be used as a destination', () {
    final unknown = Place(
      id: 'test-unknown',
      name: 'Unknown',
      nameAr: '',
      description: '',
      descriptionAr: '',
      location: '',
      locationAr: '',
      imageUrl: '',
      rating: 0,
      category: 'heritage',
    );
    const area = PlaceVisitFacts(
      placeId: 'test-unknown',
      gpsLat: 31.95,
      gpsLon: 35.93,
      gpsPrecision: 'area_reference',
      gpsSourceUrl: 'https://whc.unesco.org',
    );
    expect(PlaceMapLinks.search(unknown, research: area), isNull);
  });

  test('day route hands reviewed coordinates to Google Maps in order', () {
    final places = JordanPlaceSeed.places.take(3).toList();
    final route = PlaceMapLinks.dayRoute(places)!;
    expect(route.host, 'www.google.com');
    expect(route.queryParameters['origin'], PlaceMapLinks.query(places.first));
    expect(
      route.queryParameters['destination'],
      PlaceMapLinks.query(places.last),
    );
    expect(route.queryParameters['waypoints'], PlaceMapLinks.query(places[1]));
    expect(route.queryParameters['travelmode'], 'driving');
  });

  test('generated image and missing Arabic name status remain explicit', () {
    final illustrative = JordanPlaceSeed.offlinePlaces.firstWhere(
      (place) => place.hasIllustrativeImage,
    );
    expect(illustrative.hasIllustrativeImage, isTrue);
    expect(illustrative.hasVerifiedArabicName, isFalse);
    final documentary = JordanPlaceSeed.offlinePlaces.firstWhere(
      (place) => !place.hasIllustrativeImage,
    );
    expect(documentary.hasIllustrativeImage, isFalse);
  });

  testWidgets('Home highlights places and links to travel tools', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(800, 1200);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: HomeScreen()),
      ),
    );
    await tester.pump();
    expect(find.byKey(const Key('home_featured_carousel')), findsOneWidget);
    expect(find.text('Your journey, your way'), findsOneWidget);
    expect(find.byKey(const Key('home_more_features_grid')), findsOneWidget);
    expect(find.text('AI planner'), findsOneWidget);
    expect(find.text('Marketplace'), findsOneWidget);
    expect(find.text('Passport'), findsOneWidget);
    expect(find.text('Food'), findsOneWidget);
    await tester.pumpWidget(const SizedBox.shrink());
  });

  testWidgets('Explore accepts a category selected from the home screen', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(800, 1200);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    final hikingCount =
        JordanPlaceSeed.places
            .where((place) => place.category == 'hiking')
            .length;

    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(
          home: ExploreScreen(initialCategory: 'hiking'),
        ),
      ),
    );
    await tester.pump();
    expect(find.text('$hikingCount Jordan destinations'), findsOneWidget);
    await tester.pumpWidget(const SizedBox.shrink());
  });

  testWidgets('Explore shows the imported directory and 12 governorates', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(800, 1200);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: ExploreScreen()),
      ),
    );
    await tester.pump();
    final count = JordanPlaceSeed.places.length;
    expect(find.text('$count Jordan destinations'), findsOneWidget);
    expect(find.byKey(const Key('explore_place_grid')), findsOneWidget);
    expect(
      find.byKey(Key('explore_place_${JordanPlaceSeed.places.first.id}')),
      findsWidgets,
    );

    final locationTab = find.byKey(const Key('explore_map_view'));
    await tester.ensureVisible(locationTab);
    await tester.tap(locationTab);
    await tester.pumpAndSettle();
    final summary = find.byKey(const Key('explore_locations_summary'));
    await tester.ensureVisible(summary);
    await tester.pumpAndSettle();
    final summaryTexts = find.descendant(
      of: summary,
      matching: find.byType(Text),
    );
    expect(summaryTexts, findsNWidgets(2));
    expect(
      tester.widget<Text>(summaryTexts.first).data,
      contains('$count locations across'),
    );
    await tester.pumpWidget(const SizedBox.shrink());
  });
}
