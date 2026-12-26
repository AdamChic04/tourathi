import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/ai_planner/jordan_price_catalog.dart';
import 'package:tourathi/features/ai_planner/saved_plans_store.dart';
import 'package:tourathi/features/ai_planner/trip_plan_generator.dart';

SavedPlanRecord record(String id) => SavedPlanRecord(
  id: id,
  createdAt: DateTime.utc(2026, 12, 24),
  destination: 'Jordan',
  budget: 100,
  travelers: 1,
  daysCount: 1,
  interests: const [],
  pace: 'balanced',
  discovery: 'mixed',
  visitorClass: 'international',
  estimatedLow: 0,
  estimatedHigh: 0,
  usedAi: false,
  days: const [],
  priceSnapshots: const {},
);

const preferences = PlannerPreferences(
  destination: 'Jordan',
  budget: 10,
  travelers: 1,
  days: 1,
  interests: {},
  pace: 'balanced',
  discovery: 'mixed',
  visitorClass: VisitorRateClass.international,
);

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(JordanPlaceSeed.loadBundledPlaces);
  setUp(() => SharedPreferences.setMockInitialValues({}));

  test('concurrent saves and deletes preserve the ordered updates', () async {
    final store = SavedPlansStore.instance;
    await Future.wait([store.save(record('a')), store.save(record('b'))]);
    final writes = [
      store.delete('a'),
      store.save(record('c')),
      store.save(record('d')),
    ];
    final reading = store.load();
    await Future.wait(writes);
    expect((await reading).map((p) => p.id).toSet(), {'b', 'c', 'd'});
  });

  test('AI proposal outside budget falls back and is labeled local', () async {
    final client = MockClient((request) async {
      final payload = jsonDecode(request.body) as Map<String, dynamic>;
      final places = (payload['places'] as List).cast<Map<String, dynamic>>();
      final expensive = places.firstWhere((p) => (p['costLow'] as num) > 10);
      return http.Response(
        jsonEncode({
          'days': [
            {
              'placeIds': [expensive['id']],
            },
          ],
          'explanation': 'AI proposal',
        }),
        200,
      );
    });
    final result = await TripPlanGenerator(
      client: client,
      endpoint: 'https://example.test/planner',
    ).generate(preferences);
    expect(result.days, isNotEmpty);
    expect(result.usedAi, isFalse);
    expect(result.statusMessage, contains('on-device'));
    expect(result.estimatedLow, lessThanOrEqualTo(10));
  });

  test(
    'service failure falls back without claiming AI generated the plan',
    () async {
      final client = MockClient((_) async => http.Response('unavailable', 503));
      final result = await TripPlanGenerator(
        client: client,
        endpoint: 'https://example.test/planner',
      ).generate(preferences);
      expect(result.days, isNotEmpty);
      expect(result.usedAi, isFalse);
      expect(result.statusMessage, contains('on-device'));
    },
  );

  test('insecure AI endpoints never receive traveler preferences', () async {
    var called = false;
    final client = MockClient((_) async {
      called = true;
      return http.Response('{}', 200);
    });
    final result = await TripPlanGenerator(
      client: client,
      endpoint: 'http://example.test/api/plan',
    ).generate(preferences);
    expect(called, isFalse);
    expect(result.usedAi, isFalse);
    expect(result.days, isNotEmpty);
  });
}
