import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/ai_planner/my_plans_screen.dart';
import 'package:tourathi/features/ai_planner/saved_plans_store.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(JordanPlaceSeed.loadBundledPlaces);

  testWidgets('Deleting a plan removes it and confirms the deletion', (
    tester,
  ) async {
    SharedPreferences.setMockInitialValues({});
    await SavedPlansStore.instance.save(
      SavedPlanRecord(
        id: 'only-plan',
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
        days: [
          SavedPlanDay(
            region: 'Jordan',
            placeIds: [JordanPlaceSeed.places.first.id],
          ),
        ],
        priceSnapshots: const {},
      ),
    );
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: MyPlansScreen()),
      ),
    );
    await tester.pumpAndSettle();

    await tester.tap(find.byTooltip('More options'));
    await tester.pumpAndSettle();
    await tester.tap(find.textContaining('Delete').last);
    await tester.pumpAndSettle();
    await tester.tap(find.widgetWithText(FilledButton, 'Delete'));
    await tester.pumpAndSettle();

    expect(find.textContaining('Could not delete plan'), findsNothing);
    expect(find.text('Plan deleted.'), findsOneWidget);
    expect(find.text('No saved plans yet'), findsOneWidget);
  });
}
