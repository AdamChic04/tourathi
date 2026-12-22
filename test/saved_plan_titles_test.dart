import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/auth/demo_session.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/ai_planner/saved_plans_store.dart';

SavedPlanRecord plan(String id, List<String> stops) => SavedPlanRecord(
  id: id,
  createdAt: DateTime.utc(2026, 12, 18),
  destination: 'Jordan',
  budget: 100,
  travelers: 2,
  daysCount: 1,
  interests: const [],
  pace: 'balanced',
  discovery: 'mixed',
  visitorClass: 'international',
  estimatedLow: 10,
  estimatedHigh: 20,
  usedAi: false,
  days: [SavedPlanDay(region: 'Jordan', placeIds: stops)],
  priceSnapshots: const {},
);

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(JordanPlaceSeed.loadBundledPlaces);
  setUp(() => SharedPreferences.setMockInitialValues({}));

  test('plans are isolated between local sessions', () async {
    final store = SavedPlansStore.instance;
    await DemoSession.enter('tourist');
    await store.save(plan('private', []));
    await DemoSession.enter('organizer');
    expect(await store.load(), isEmpty);
    await store.delete('private');
    await DemoSession.enter('tourist');
    expect((await store.load()).single.id, 'private');
    await DemoSession.leave();
  });

  test('titles reflect stops and remain unique for identical trips', () async {
    final places = JordanPlaceSeed.places.take(3).toList();
    final store = SavedPlansStore.instance;
    final first = plan('1', [places[0].id, places[1].id]);
    await store.save(first);
    await store.save(plan('2', [places[0].id, places[1].id]));
    await store.save(plan('3', [places[2].id]));
    final saved = {for (final p in await store.load()) p.id: p};
    expect(saved['1']!.title, contains(places[0].name));
    expect(saved['2']!.title, isNot(saved['1']!.title));
    expect(saved['3']!.title, contains(places[2].name));
    expect(saved.values.map((p) => p.title).toSet(), hasLength(3));
    expect(saved.values.map((p) => p.titleAr).toSet(), hasLength(3));
    await store.save(plan('1', [places[2].id]));
    expect((await store.load()).first.title, saved['1']!.title);
    expect((await store.load()).first.destination, 'Jordan');
  });

  test(
    'legacy plans receive stable titles and persist on the next save',
    () async {
      final id = JordanPlaceSeed.places.first.id;
      final a =
          plan('a', [id]).toJson()
            ..remove('title')
            ..remove('titleAr');
      final b =
          plan('b', [id]).toJson()
            ..remove('title')
            ..remove('titleAr');
      SharedPreferences.setMockInitialValues({
        'tourathi.saved_ai_plans.v2.demo-guest': jsonEncode([b, a]),
      });
      final store = SavedPlansStore.instance;
      final before = {for (final p in await store.load()) p.id: p.title};
      expect(before.values.toSet(), hasLength(2));
      await store.delete('a');
      expect((await store.load()).single.title, before['b']);
    },
  );
}
