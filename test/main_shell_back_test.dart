import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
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

  testWidgets('Android back returns to Home before leaving the app', (
    tester,
  ) async {
    SharedPreferences.setMockInitialValues({});
    tester.view.physicalSize = const Size(412, 915);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);

    var exits = 0;
    final messenger = tester.binding.defaultBinaryMessenger;
    messenger.setMockMethodCallHandler(SystemChannels.platform, (call) async {
      if (call.method == 'SystemNavigator.pop') exits++;
      return null;
    });
    addTearDown(
      () => messenger.setMockMethodCallHandler(SystemChannels.platform, null),
    );

    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: MainShell()),
      ),
    );
    await tester.pump(const Duration(milliseconds: 400));

    int selectedTab() =>
        tester.widget<HeritageNav>(find.byType(HeritageNav)).index;

    await tester.tap(
      find.descendant(
        of: find.byType(HeritageNav),
        matching: find.text('Discover'),
      ),
    );
    await tester.pump(const Duration(milliseconds: 400));
    expect(selectedTab(), 1);

    tester.state<ScaffoldState>(find.byType(Scaffold).first).openDrawer();
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 400));
    await tester.binding.handlePopRoute();
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 400));
    expect(find.byType(Drawer), findsNothing);
    expect(selectedTab(), 1, reason: 'Back only closes the open menu');

    await tester.binding.handlePopRoute();
    await tester.pump(const Duration(milliseconds: 400));
    expect(exits, 0, reason: 'Back on Discover must not close the app');
    expect(selectedTab(), 0);

    await tester.binding.handlePopRoute();
    await tester.pump(const Duration(milliseconds: 400));
    expect(exits, 1, reason: 'Back on Home still leaves the app');
  });
}
