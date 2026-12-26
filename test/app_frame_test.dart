import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/app.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/explore/explore_screen.dart';

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    await JordanPlaceSeed.loadBundledPlaces();
  });
  setUp(() => SharedPreferences.setMockInitialValues({}));

  Future<void> openDiscover(
    WidgetTester tester,
    Size size, {
    double textScale = 1,
  }) async {
    tester.view.physicalSize = size;
    tester.view.devicePixelRatio = 1;
    tester.platformDispatcher.textScaleFactorTestValue = textScale;
    addTearDown(tester.view.reset);
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: MaterialApp(
          builder: (_, child) => AppFrame(child: child!),
          home: const ExploreScreen(),
        ),
      ),
    );
    await tester.pump();
  }

  int columns(WidgetTester tester) =>
      (tester
                  .widget<SliverGrid>(
                    find.byKey(const Key('explore_place_grid')),
                  )
                  .gridDelegate
              as SliverGridDelegateWithFixedCrossAxisCount)
          .crossAxisCount;

  testWidgets('Discover keeps two columns in a wide browser window', (
    tester,
  ) async {
    await openDiscover(tester, const Size(1400, 1000));
    expect(
      MediaQuery.sizeOf(tester.element(find.byType(ExploreScreen))),
      const Size(480, 1000),
    );
    expect(columns(tester), 2);
    expect(tester.takeException(), isNull);
  });

  testWidgets('Phones keep their own width and long names fit the cards', (
    tester,
  ) async {
    await openDiscover(tester, const Size(430, 932), textScale: 1.3);
    expect(
      MediaQuery.sizeOf(tester.element(find.byType(ExploreScreen))),
      const Size(430, 932),
    );
    expect(columns(tester), 2);
    await tester.drag(find.byType(CustomScrollView), const Offset(0, -1500));
    await tester.pump();
    expect(tester.takeException(), isNull);
  });
}
