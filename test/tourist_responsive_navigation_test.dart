import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/core/widgets/heritage_design.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/shell/main_shell.dart';

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    await JordanPlaceSeed.loadBundledPlaces();
  });

  for (final width in [320.0, 768.0, 1024.0, 1440.0]) {
    testWidgets('Tourist navigation fits at ${width.toInt()} pixels', (
      tester,
    ) async {
      SharedPreferences.setMockInitialValues({});
      tester.view.physicalSize = Size(width, 900);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      await tester.pumpWidget(
        ChangeNotifierProvider<AppProvider>(
          create: (_) => _OfflineAppProvider(),
          child: const MaterialApp(home: MainShell()),
        ),
      );
      await tester.pump(const Duration(milliseconds: 400));
      if (width >= 1000) {
        expect(find.byType(TouristNavigationRail), findsOneWidget);
        await tester.tap(
          find.descendant(
            of: find.byType(TouristNavigationRail),
            matching: find.text('Discover'),
          ),
        );
      } else {
        expect(find.byType(HeritageNav), findsOneWidget);
        await tester.tap(
          find.descendant(
            of: find.byType(HeritageNav),
            matching: find.text('Discover'),
          ),
        );
      }
      await tester.pump(const Duration(milliseconds: 400));
      expect(tester.takeException(), isNull);
    });
  }
}

class _OfflineAppProvider extends AppProvider {
  @override
  Future<void> refreshPlaces() async {}
}
