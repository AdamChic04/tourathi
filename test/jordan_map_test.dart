import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/ai_planner/saved_plans_store.dart';
import 'package:tourathi/features/map/map_destination_card.dart';
import 'package:tourathi/features/map/jordan_base_map.dart';
import 'package:tourathi/features/map/jordan_map_screen.dart';
import 'package:tourathi/features/map/destination_map_button.dart';
import 'package:tourathi/features/map/jordan_gis.dart';
import 'package:tourathi/features/map/map_clusters.dart';
import 'package:tourathi/features/map/map_point_repository.dart';
import 'package:tourathi/features/map/map_routing_service.dart';

class _TestTiles extends TileProvider {
  @override
  ImageProvider getImage(TileCoordinates coordinates, TileLayer options) =>
      const AssetImage('assets/images/places/maan-petra.webp');
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    await JordanPlaceSeed.loadBundledPlaces();
    await MapPointRepository.load();
    await JordanGis.load();
  });
  const points = [LatLng(31.95, 35.93), LatLng(31.951, 35.931)];

  test('Only sourced site coordinates are used for destination buttons', () {
    final mapped = JordanPlaceSeed.places.where(
      (place) => MapPointRepository.forPlace(place) != null,
    );
    expect(mapped.length, JordanPlaceSeed.places.length);
    expect(mapped, isNotEmpty);
    expect(
      JordanPlaceSeed.places.map((p) => p.id),
      containsAll(JordanPlaceSeed.offlinePlaces.map((p) => p.id)),
    );
    expect(
      mapped.every((p) => !MapPointRepository.forPlace(p)!.isArea),
      isTrue,
    );
    final petra = JordanPlaceSeed.places.firstWhere(
      (p) => p.id == 'maan-petra',
    );
    expect(MapPointRepository.forPlace(petra)!.isArea, isFalse);
  });

  test(
    'A user can set and remove a local pin for a reviewed destination',
    () async {
      SharedPreferences.setMockInitialValues({});
      final place = JordanPlaceSeed.places.first;
      final original = MapPointRepository.forPlace(place)!.point;
      await MapPointRepository.setUserPin(place.id, points.first);
      expect(MapPointRepository.forPlace(place)!.isUser, isTrue);
      expect(MapPointRepository.forPlace(place)!.point, points.first);
      await MapPointRepository.removeUserPin(place.id);
      expect(MapPointRepository.forPlace(place)!.point, original);
    },
  );

  test('Nearby pins cluster at low zoom and separate at high zoom', () {
    final low = MapClusters.group(points, (p) => p, 7);
    expect(low.length, 1);
    expect(low.single, hasLength(2));
    expect(MapClusters.group(points, (p) => p, 16), hasLength(2));
    expect(MapClusters.center(points).latitude, closeTo(31.9505, 0.00001));
  });

  testWidgets('Highlighted and normal destination controls are interactive', (
    tester,
  ) async {
    final petra = JordanPlaceSeed.places.firstWhere(
      (p) => p.id == 'maan-petra',
    );
    var taps = 0;
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: Center(
            child: DestinationMapButton(
              place: petra,
              arabic: false,
              highlighted: true,
              selected: false,
              onPressed: () => taps++,
            ),
          ),
        ),
      ),
    );
    expect(find.byIcon(Icons.landscape_rounded), findsOneWidget);
    await tester.tap(find.byType(DestinationMapButton));
    expect(taps, 1);
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: Center(
            child: DestinationMapButton(
              place: petra,
              arabic: false,
              highlighted: false,
              selected: true,
              onPressed: () => taps++,
            ),
          ),
        ),
      ),
    );
    expect(find.byIcon(Icons.place_outlined), findsOneWidget);
    await tester.tap(find.byType(DestinationMapButton));
    expect(taps, 2);
  });

  test('OSRM route requests use longitude first and decode geometry', () async {
    final client = MockClient((request) async {
      expect(request.url.host, 'router.example.org');
      expect(request.url.path, contains('/route/v1/driving/35.93,31.95;'));
      expect(request.url.queryParameters['geometries'], 'geojson');
      return http.Response(
        jsonEncode({
          'routes': [
            {
              'distance': 1200,
              'duration': 180,
              'geometry': {
                'coordinates': [
                  [35.93, 31.95],
                  [35.931, 31.951],
                ],
              },
            },
          ],
        }),
        200,
      );
    });
    final route = await MapRoutingService(
      mapboxToken: '',
      osrmBase: 'https://router.example.org/',
      client: client,
    ).driving(points);
    expect(route.points, hasLength(2));
    expect(route.distanceMeters, 1200);
    expect(route.durationSeconds, 180);
  });

  test('Routing rejects missing stops and server failures', () async {
    final service = MapRoutingService(
      mapboxToken: '',
      client: MockClient((_) async => http.Response('', 503)),
    );
    await expectLater(service.driving([points.first]), throwsArgumentError);
    await expectLater(service.driving(points), throwsStateError);
  });

  testWidgets(
    'Single-stop itinerary offers directions without extra map controls',
    (tester) async {
      SharedPreferences.setMockInitialValues({});
      tester.view.physicalSize = const Size(430, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final plan = SavedPlanRecord(
        id: 'test-plan',
        createdAt: DateTime(2026, 12, 18),
        destination: 'Jordan',
        budget: 100,
        travelers: 1,
        daysCount: 1,
        interests: const [],
        pace: 'normal',
        discovery: 'all',
        visitorClass: 'adult',
        estimatedLow: 0,
        estimatedHigh: 100,
        usedAi: false,
        days: const [
          SavedPlanDay(region: 'Amman', placeIds: ['amman-citadel']),
        ],
        priceSnapshots: const {},
      );
      await tester.pumpWidget(
        ChangeNotifierProvider(
          create: (_) => AppProvider(),
          child: MaterialApp(
            home: JordanMapScreen(plan: plan, tileProvider: _TestTiles()),
          ),
        ),
      );
      await tester.pump();
      await tester.pump(const Duration(milliseconds: 500));
      expect(find.text('Itinerary stops'), findsOneWidget);
      expect(find.byType(MapDestinationCard), findsOneWidget);
      expect(find.text('Get directions'), findsOneWidget);
      expect(find.text(jordanStreetAttribution), findsOneWidget);
      expect(find.text('Route'), findsNothing);
      await tester.tap(find.byType(MapDestinationCard));
      await tester.pump();
      expect(find.byType(MapSelectedDestinationCard), findsOneWidget);
      expect(find.text('Driving route'), findsNothing);
      expect(find.text('Set pin'), findsNothing);
      expect(find.text('Location source'), findsNothing);
      expect(find.textContaining('Route requests are sent'), findsNothing);
      expect(tester.takeException(), isNull);
    },
  );

  testWidgets('Itinerary route draws the selected day and can be hidden', (
    tester,
  ) async {
    SharedPreferences.setMockInitialValues({});
    tester.view.physicalSize = const Size(430, 900);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    var requests = 0;
    final service = MapRoutingService(
      mapboxToken: '',
      osrmBase: 'https://router.example.org',
      client: MockClient((request) async {
        requests++;
        expect(request.url.path, contains('/route/v1/driving/'));
        return http.Response(
          jsonEncode({
            'routes': [
              {
                'distance': 1200,
                'duration': 180,
                'geometry': {
                  'coordinates': [
                    [35.93, 31.95],
                    [35.931, 31.951],
                  ],
                },
              },
            ],
          }),
          200,
        );
      }),
    );
    final plan = SavedPlanRecord(
      id: 'route-test',
      createdAt: DateTime(2026, 12, 18),
      destination: 'Amman',
      budget: 100,
      travelers: 1,
      daysCount: 1,
      interests: const [],
      pace: 'normal',
      discovery: 'all',
      visitorClass: 'adult',
      estimatedLow: 0,
      estimatedHigh: 100,
      usedAi: false,
      days: const [
        SavedPlanDay(
          region: 'Amman',
          placeIds: ['amman-citadel', 'amman-roman-theatre'],
        ),
      ],
      priceSnapshots: const {},
    );
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: MaterialApp(
          home: JordanMapScreen(
            plan: plan,
            tileProvider: _TestTiles(),
            routingService: service,
          ),
        ),
      ),
    );
    await tester.pump();
    await tester.tap(find.text('Show day route'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(requests, 1);
    expect(find.byType(PolylineLayer), findsOneWidget);
    expect(find.text('1.2 km · 3 min'), findsOneWidget);
    await tester.tap(find.text('Hide route'));
    await tester.pump();
    expect(find.byType(PolylineLayer), findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('Map searches destinations and switches layers', (tester) async {
    SharedPreferences.setMockInitialValues({});
    tester.view.physicalSize = const Size(900, 1600);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: MaterialApp(home: JordanMapScreen(tileProvider: _TestTiles())),
      ),
    );
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(find.byType(FlutterMap), findsOneWidget);
    // The heritage areas and the cover over the neighbouring countries.
    expect(find.byType(PolygonLayer), findsNWidgets(2));
    expect(find.byType(JordanFocusLayer), findsOneWidget);
    expect(find.text(jordanStreetAttribution), findsOneWidget);
    await tester.tap(find.byTooltip('Satellite view'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(find.textContaining('Esri, Vantor'), findsOneWidget);
    await tester.tap(find.byTooltip('GIS layers and filters'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(find.text('GIS map layers'), findsOneWidget);
    await tester.tap(find.text('Topographic map'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(
      tester.widget<TileLayer>(find.byType(TileLayer)).urlTemplate,
      contains('World_Topo_Map'),
    );
    await tester.tap(find.text('Topographic map'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    await tester.tap(find.text('Filter by governorate'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    await tester.tap(find.text('Amman').last);
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(find.byType(InputChip), findsWidgets);
    await tester.tap(
      find.descendant(
        of: find.byType(InputChip).first,
        matching: find.byIcon(Icons.clear),
      ),
    );
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    await tester.enterText(find.byType(TextField), 'Petra');
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(find.byType(ListTile), findsWidgets);
    await tester.tap(find.byType(ListTile).first);
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));
    expect(find.text('Details'), findsOneWidget);
    expect(find.text('Navigate'), findsOneWidget);
    expect(find.text('Driving route'), findsNothing);
    expect(find.text('Set pin'), findsNothing);
    expect(find.text('Location source'), findsNothing);
    expect(find.textContaining('Route requests are sent'), findsNothing);
    expect(tester.takeException(), isNull);
  });
}
