import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/ai_planner/trip_plan_generator.dart';
import 'package:tourathi/features/ai_planner/jordan_price_catalog.dart';

PlannerPreferences preferences({
  String destination = 'Jordan',
  double budget = 100000,
  int travelers = 1,
  int days = 30,
  Set<String> interests = const <String>{},
  String discovery = 'mixed',
  String pace = 'active',
  String dietaryNeeds = '',
}) => PlannerPreferences(
  destination: destination,
  budget: budget,
  travelers: travelers,
  days: days,
  interests: interests,
  pace: pace,
  discovery: discovery,
  visitorClass: VisitorRateClass.international,
  dietaryNeeds: dietaryNeeds,
);

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    await JordanPlaceSeed.loadBundledPlaces();
  });

  test('planner only schedules places with verified price records', () async {
    final result = await TripPlanGenerator().generate(preferences());
    final places = result.days.expand((day) => day.places).toList();
    expect(places, isNotEmpty);
    expect(places.map((place) => place.id).toSet().length, places.length);
    expect(
      places.every((place) => JordanPriceCatalog.forPlace(place).isVerified),
      isTrue,
    );
  });

  test(
    'wizard preferences find exact price-matched mapped destinations',
    () async {
      final result = await TripPlanGenerator().generate(
        preferences(
          budget: 100,
          travelers: 3,
          days: 3,
          interests: {'culture'},
          discovery: 'famous',
          pace: 'relaxed',
        ),
      );
      expect(result.days.expand((day) => day.places), isNotEmpty);
    },
  );

  test('a place with no published admission price is excluded', () async {
    final result = await TripPlanGenerator().generate(
      preferences(
        destination: 'Balqa',
        budget: 1,
        days: 1,
        pace: 'relaxed',
        interests: {'nature'},
        discovery: 'mixed',
      ),
    );
    final places = result.days.expand((day) => day.places).toList();
    expect(places.every((place) => place.name != 'Wadi Shuaib'), isTrue);
    expect(
      JordanPriceCatalog.forPlaceId('balqa-wadi-shuaib').isVerified,
      isFalse,
    );
  });

  test('known published fees remain budget-gated', () async {
    final result = await TripPlanGenerator().generate(
      preferences(
        destination: 'Amman',
        budget: 1,
        days: 2,
        interests: {'culture'},
        discovery: 'mixed',
        pace: 'active',
      ),
    );
    // When the remaining activity budget is too small, known fee-based stops
    // cannot silently be marked free.
    expect(result.estimatedLow <= 1, isTrue);
    expect(
      result.days
          .expand((day) => day.places)
          .every((place) => JordanPriceCatalog.forPlace(place).isVerified),
      isTrue,
    );
  });

  test('dietary needs omit venues with unverified ingredient data', () async {
    final result = await TripPlanGenerator().generate(
      preferences(dietaryNeeds: 'nut allergy'),
    );
    final places = result.days.expand((day) => day.places).toList();
    expect(places, isNotEmpty);
    expect(places.every((place) => place.category != 'food'), isTrue);
    expect(result.explanation, contains('allergen data are not verified'));
  });
}
