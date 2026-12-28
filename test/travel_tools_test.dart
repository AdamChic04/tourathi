import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/opening_hours.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/food/dish_guide.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/data/models/models.dart';
import 'package:tourathi/features/ai_planner/saved_plans_store.dart';
import 'package:tourathi/features/food/dish_guide_screen.dart';
import 'package:tourathi/features/food/restaurants_tab.dart';
import 'package:tourathi/features/offline_trip/offline_pack.dart';
import 'package:tourathi/features/offline_trip/offline_trip.dart';
import 'package:tourathi/features/travel_tools/fair_prices_screen.dart';
import 'package:tourathi/features/travel_tools/place_tips.dart';
import 'package:tourathi/features/travel_tools/sun_times.dart';
import 'package:tourathi/features/travel_tools/travel_data.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await JordanPlaceSeed.loadBundledPlaces();
  });
  setUp(() => SharedPreferences.setMockInitialValues({}));

  Place place(String id) =>
      JordanPlaceSeed.places.firstWhere((p) => p.id == id);

  test('sun times agree with the almanac for Amman', () {
    void near(int actual, int hour, int minute) =>
        expect(actual, closeTo(hour * 60 + minute, 5));
    final winter = SunTimes.of(DateTime(2026, 12, 28), 31.95, 35.93);
    near(winter.sunrise, 7, 34);
    near(winter.sunset, 17, 40);
    final summer = SunTimes.of(DateTime(2026, 6, 21), 31.95, 35.93);
    near(summer.sunrise, 5, 32);
    near(summer.sunset, 19, 45);
    expect(winter.morningEnds, greaterThan(winter.sunrise));
    expect(winter.eveningStarts, lessThan(winter.sunset));
  });

  test('the bundled travel files are complete', () async {
    final roads = await TravelData.roads();
    expect(roads.map((r) => r.title(false)), [
      'Desert Highway',
      "King's Highway",
    ]);
    for (final r in roads) {
      expect(r.stops.where((s) => s.kind == 'fuel').length, greaterThan(20));
      expect(r.stops.every((s) => s.town < r.towns.length), isTrue);
    }
    expect((await TravelData.cashMachines()).length, greaterThan(300));
    final trails = await TravelData.trails();
    expect({for (final a in trails) a.id}, {'petra', 'dana', 'rum'});
    for (final a in trails) {
      expect(a.lines.length, greaterThan(300));
      expect(a.points.every((p) => a.contains(p.at)), isTrue);
    }
    for (final p in JordanPlaceSeed.places) {
      final road = await TravelData.access(p.id);
      if (road != null) expect(road.$1, isIn(['paved', 'rough']));
    }
  });

  test('car advice claims only what is known', () {
    expect(carTip('maan-wadi-rum', null)!.$2, contains('4x4'));
    expect(carTip('x', ('paved', 40))!.$2, contains('normal car'));
    expect(carTip('x', ('rough', 40))!.$2, contains('unpaved'));
    expect(carTip('x', null), isNull);
  });

  test('packing follows the places and the season', () {
    String all(List<String> ids, int month) =>
        packingTips(ids.map(place), month: month).map((t) => t.$2).join(' ');
    expect(all(['karak-wadi-bin-hammad'], 5), contains('Water shoes'));
    expect(all(['maan-wadi-rum'], 7), contains('power bank'));
    expect(all(['maan-wadi-rum'], 7), isNot(contains('warm layer')));
    expect(all(['maan-wadi-rum'], 1), contains('warm layer'));
    expect(all(['balqa-prophet-shuaib-shrine'], 5), contains('scarf'));
    expect(all(['maan-petra', 'maan-wadi-rum'], 5).split('Cash in').length, 2);
  });

  test('light and crowds', () {
    final petra = visitTips(place('maan-petra'), day: DateTime(2026, 12, 28));
    expect(petra.length, 3);
    expect(petra.last.$2, contains('17:'));
    expect(visitTips(place('listing-ya-hala-restaurant')), isEmpty);
  });

  test('a WhatsApp message keeps its text', () {
    final link = whatsAppLink('+962 79 123 4567', 'Hi, I booked for 3/1 & 4/1');
    expect(link.path, '/962791234567');
    expect(link.queryParameters['text'], 'Hi, I booked for 3/1 & 4/1');
  });

  test('every fair price has a source', () {
    for (final (_, _, _, prices) in FairPrices.groups) {
      for (final p in prices) {
        expect(Uri.parse(p.source).isScheme('https'), isTrue);
      }
    }
  });

  group('menu guide', () {
    test('never offers what a person avoids', () {
      Dish dish(String en) => DishGuide.dishes.firstWhere((d) => d.en == en);
      expect(dish('Mansaf').fits({Avoid.dairy}), 2);
      expect(dish('Knafeh').fits({Avoid.nuts}), 2);
      expect(dish('Mansaf').fits({Avoid.nuts}), 1);
      expect(dish('Foul').fits({Avoid.meat, Avoid.dairy, Avoid.eggs}), 0);
      expect(DishGuide.card({Avoid.nuts}, allergy: true), contains('المكسرات'));
    });

    testWidgets('filters and shows the card in Arabic', (tester) async {
      tester.view.physicalSize = const Size(430, 1600);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      await tester.pumpWidget(
        ChangeNotifierProvider(
          create: (_) => AppProvider(),
          child: const MaterialApp(home: DishGuideScreen()),
        ),
      );
      await tester.pump();
      expect(find.text('${DishGuide.dishes.length} dishes'), findsOneWidget);
      await tester.tap(find.byKey(const Key('diet_vegan')));
      await tester.pump();
      expect(find.textContaining('Mansaf'), findsNothing);
      await tester.tap(find.byKey(const Key('card_allergy')));
      await tester.pumpAndSettle();
      expect(find.byKey(const Key('waiter_card')), findsOneWidget);
    });
  });

  group('offline pack', () {
    SavedPlanRecord plan(String id) => SavedPlanRecord.fromJson({
      'id': id,
      'createdAt': '2026-12-28T00:00:00.000',
      'destination': 'Jordan',
      'budget': 100,
      'travelers': 2,
      'daysCount': 1,
      'interests': <String>[],
      'pace': 'relaxed',
      'discovery': 'mixed',
      'visitorClass': 'international',
      'estimatedLow': 0,
      'estimatedHigh': 0,
      'usedAi': false,
      'days': [
        {
          'region': 'Petra & Wadi Musa',
          'placeIds': ['maan-petra', 'maan-wadi-rum'],
        },
      ],
      'placeReasons': <String, String>{},
    });
    http.Response road(http.Request r) => http.Response(
      jsonEncode({
        'routes': [
          {
            'distance': 100,
            'duration': 10,
            'geometry': {
              'coordinates': [
                [35.4, 30.3],
                [35.4, 29.6],
              ],
            },
            'legs': [
              {'steps': <Object>[]},
            ],
          },
        ],
      }),
      200,
    );

    test('one tap saves every trip and keeps contacts', () async {
      await OfflinePackStore.store(
        const OfflinePack(
          contacts: [PackContact('Camp', '+962791234567', 'Rum village')],
        ),
      );
      await SavedPlansStore.instance.save(plan('a'));
      final r = await OfflinePackStore.saveAll(
        trips: OfflineTripStore(client: MockClient((r) async => road(r))),
      );
      expect((r.trips, r.tripsFailed), (1, 0));
      final trip = await OfflineTripStore.load('a');
      expect(trip!.days.single.hasRoute, isTrue);
      final pack = await OfflinePackStore.load();
      expect(pack.savedOn, isNotNull);
      expect(pack.contacts.single.name, 'Camp');
    });

    test('without internet it says so and is not marked as saved', () async {
      await SavedPlansStore.instance.save(plan('b'));
      final r = await OfflinePackStore.saveAll(
        trips: OfflineTripStore(
          client: MockClient((_) async => http.Response('', 503)),
        ),
      );
      expect(r.tripsFailed, 1);
      expect((await OfflinePackStore.load()).savedOn, isNull);
    });
  });

  test('distances to cash machines are sorted', () async {
    final all = await TravelData.cashMachines();
    final near = nearest(all, const LatLng(29.5267, 35.0060));
    expect(near.first.$2, lessThan(3000));
    expect(near.first.$2, lessThanOrEqualTo(near[1].$2));
    expect(OpenState.clock(65), '01:05');
  });
}
