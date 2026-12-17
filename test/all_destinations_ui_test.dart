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
    final first = JordanPlaceSeed.offlinePlaces.first;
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
    JordanPlaceSeed.setRemotePlaces([remote]);
    expect(JordanPlaceSeed.places.length, JordanPlaceSeed.bundledRecordCount);
    expect(JordanPlaceSeed.places.first.name, 'Updated in database');
    expect(
      JordanPlaceSeed.places.last.imageUrl,
      JordanPlaceSeed.offlinePlaces.last.imageUrl,
    );
    expect(
      JordanPlaceSeed.places.map((p) => p.id).toSet().length,
      JordanPlaceSeed.bundledRecordCount,
    );
    JordanPlaceSeed.setRemotePlaces(JordanPlaceSeed.offlinePlaces);
  });

  test('Explicitly hidden destinations stay out of bundled fallback', () {
    final first = JordanPlaceSeed.offlinePlaces.first;
    JordanPlaceSeed.setHiddenPlaceIds([first.id]);
    addTearDown(() => JordanPlaceSeed.setHiddenPlaceIds([]));
    expect(JordanPlaceSeed.places.any((p) => p.id == first.id), isFalse);
    expect(JordanPlaceSeed.places.length, JordanPlaceSeed.bundledRecordCount! - 1);
    JordanPlaceSeed.setHiddenPlaceIds([]);
    expect(JordanPlaceSeed.places.any((p) => p.id == first.id), isTrue);
  });

  test('Google Maps links do not invent pins for unverified locations', () {
    final place = JordanPlaceSeed.offlinePlaces.first;
    final url = PlaceMapLinks.search(place);
    expect(url.host, 'www.google.com');
    expect(url.queryParameters['query'], contains(place.name));
    expect(
      url.queryParameters['query'],
      contains(place.location.split(',').first),
    );
  });

  test('map uses site points, but not UNESCO area reference points', () {
    final place = JordanPlaceSeed.offlinePlaces.firstWhere(
      (p) => p.id == 'amman-citadel',
    );
    const site = PlaceVisitFacts(
      placeId: 'placeholder',
      gpsLat: 31.95401697,
      gpsLon: 35.93486821,
      gpsPrecision: 'site_point',
      gpsSourceUrl: 'https://doa.gov.jo',
    );
    const area = PlaceVisitFacts(
      placeId: 'placeholder',
      gpsLat: 31.95401697,
      gpsLon: 35.93486821,
      gpsPrecision: 'area_reference',
      gpsSourceUrl: 'https://whc.unesco.org',
    );
    expect(
      PlaceMapLinks.search(
        place,
        research: PlaceVisitFacts(
          placeId: place.id,
          gpsLat: site.gpsLat,
          gpsLon: site.gpsLon,
          gpsPrecision: site.gpsPrecision,
          gpsSourceUrl: site.gpsSourceUrl,
        ),
      ).queryParameters['query'],
      '31.95401697,35.93486821',
    );
    expect(
      PlaceMapLinks.search(
        place,
        research: PlaceVisitFacts(
          placeId: place.id,
          gpsLat: area.gpsLat,
          gpsLon: area.gpsLon,
          gpsPrecision: area.gpsPrecision,
          gpsSourceUrl: area.gpsSourceUrl,
        ),
      ).queryParameters['query'],
      contains(place.name),
    );
  });

  test('day route hands ordered stops to Google Maps', () {
    final places =
        JordanPlaceSeed.offlinePlaces
            .where((place) => place.location.startsWith('Amman Governorate'))
            .take(3)
            .toList();
    expect(places, hasLength(3));
    final route = PlaceMapLinks.dayRoute(places);
    expect(route.host, 'www.google.com');
    expect(route.queryParameters['origin'], contains(places.first.name));
    expect(route.queryParameters['destination'], contains(places.last.name));
    expect(route.queryParameters['waypoints'], contains(places[1].name));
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
    final count = JordanPlaceSeed.bundledRecordCount;
    expect(find.text('$count Jordan destinations'), findsOneWidget);
    expect(find.byKey(const Key('explore_place_grid')), findsOneWidget);
    expect(
      find.byKey(
        Key('explore_place_${JordanPlaceSeed.offlinePlaces.first.id}'),
      ),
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
