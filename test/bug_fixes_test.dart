import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/data/models/models.dart';
import 'package:tourathi/features/ai_planner/ai_planner_screen.dart';
import 'package:tourathi/features/ai_planner/number_input.dart';
import 'package:tourathi/features/map/jordan_map_screen.dart';
import 'package:tourathi/features/place_details/place_details_screen.dart';

Widget _app(Widget home) => ChangeNotifierProvider(
  create: (_) => AppProvider(),
  child: MaterialApp(home: home),
);

void _phone(WidgetTester tester, Size size) {
  tester.view.physicalSize = size;
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
}

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    await JordanPlaceSeed.loadBundledPlaces();
  });
  setUp(() => SharedPreferences.setMockInitialValues({}));

  test('Amounts accept separators and Arabic digits', () {
    expect(parseAmount('1,000'), 1000);
    expect(parseAmount('12,500.50'), 12500.5);
    expect(parseAmount('1,5'), 1.5);
    expect(parseAmount('0,125'), .125);
    expect(parseAmount('١٠٠'), 100);
    expect(parseAmount('١٬٢٥٠٫٥'), 1250.5);
    expect(parseAmount(' 100 '), 100);
    expect(parseAmount('abc'), isNull);
    expect(parseCount('٣'), 3);
  });

  test('A price range with equal ends shows one price', () {
    expect(formatRange('42', '42'), '42');
    expect(formatRange('42', '60'), '42–60');
  });

  test('Curated religious sites and museums keep their own category', () {
    int count(String category) =>
        JordanPlaceSeed.offlinePlaces
            .where((place) => place.category == category)
            .length;
    expect(count('religious'), greaterThanOrEqualTo(6));
    expect(count('museums'), greaterThanOrEqualTo(6));
  });

  test('Regions are shown in Arabic only when Arabic is selected', () {
    expect(Place.regionLabel('Amman Governorate', true), 'محافظة عمّان');
    expect(Place.regionLabel('Jordan', true), 'الأردن');
    expect(Place.regionLabel('Amman Governorate', false), 'Amman Governorate');
  });

  testWidgets('Back steps through the planner instead of closing it', (
    tester,
  ) async {
    _phone(tester, const Size(412, 915));
    await tester.pumpWidget(
      _app(
        Builder(
          builder:
              (context) => TextButton(
                onPressed:
                    () => Navigator.of(context).push(
                      MaterialPageRoute<void>(
                        builder: (_) => const AiPlannerScreen(),
                      ),
                    ),
                child: const Text('open'),
              ),
        ),
      ),
    );
    await tester.tap(find.text('open'));
    await tester.pump(const Duration(milliseconds: 500));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Continue'));
    await tester.pumpAndSettle();
    expect(find.text('STEP 2 OF 6'), findsOneWidget);

    await tester.binding.handlePopRoute();
    await tester.pumpAndSettle();
    expect(find.text('STEP 1 OF 6'), findsOneWidget);

    await tester.binding.handlePopRoute();
    await tester.pumpAndSettle();
    expect(find.byType(AiPlannerScreen), findsNothing);
  });

  for (final (name, size) in [
    ('with the keyboard open', const Size(360, 420)),
    ('in landscape', const Size(800, 336)),
  ]) {
    testWidgets('Map search fits $name', (tester) async {
      _phone(tester, size);
      await tester.pumpWidget(_app(const JordanMapScreen()));
      await tester.pump(const Duration(milliseconds: 300));
      expect(tester.takeException(), isNull);
      await tester.enterText(find.byType(TextField), 'a');
      await tester.pump(const Duration(milliseconds: 300));
      expect(tester.takeException(), isNull);
      expect(find.byType(ListTile), findsWidgets);
      await tester.pumpWidget(const SizedBox());
      await tester.pump(const Duration(seconds: 1));
    });
  }

  testWidgets('A long location fits on a 360dp phone', (tester) async {
    _phone(tester, const Size(360, 3000));
    await tester.pumpWidget(
      _app(
        const PlaceDetailsScreen(placeId: 'jerash-al-safsafeh-dibeen-trail'),
      ),
    );
    await tester.pump(const Duration(milliseconds: 500));
    expect(tester.takeException(), isNull);
  });
}
