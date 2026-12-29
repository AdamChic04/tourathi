import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/core/router/simulation_routes.dart';
import 'package:tourathi/features/ar/immersive_catalog_screen.dart';
import 'package:tourathi/features/ar/immersive_visit.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    await ImmersiveCatalog.load();
  });

  test('only the three tested bundled monuments are public', () async {
    final entries = await ImmersiveCatalog.load();
    expect(entries.map((e) => e.id).toSet(), ImmersiveVisit.sites);
    expect(entries.every(ImmersiveVisit.supports), isTrue);
    expect(SimulationRoutes.forSite('petra-treasury'), '/ar-hub');
    expect(SimulationRoutes.forSite('jerash-artemis'),
        '/ar-simulation/jerash-temple-of-artemis');
  });

  testWidgets('the new gallery only shows the three completed reconstructions',
      (tester) async {
    SharedPreferences.setMockInitialValues({});
    tester.view.physicalSize = const Size(430, 2000);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    final app = AppProvider();
    final router = GoRouter(
      routes: [
        GoRoute(
          path: '/',
          builder: (_, _) => const ImmersiveCatalogScreen(),
        ),
        GoRoute(
          path: '/ar-simulation/:id',
          builder: (_, state) => Text(state.pathParameters['id']!),
        ),
      ],
    );
    addTearDown(router.dispose);
    addTearDown(app.dispose);
    await tester.pumpWidget(ChangeNotifierProvider.value(
      value: app,
      child: MaterialApp.router(routerConfig: router),
    ));
    for (var i = 0; i < 3; i++) {
      await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 30)));
      await tester.pump();
    }
    for (final id in ImmersiveVisit.sites) {
      expect(find.byKey(Key('ar_play_$id')), findsOneWidget);
    }
    expect(find.byKey(const Key('ar_play_petra-treasury')), findsNothing);
    expect(find.text('Live AR at the monument'), findsNothing);
    expect(find.text('Play the simulation'), findsNothing);
    await tester.tap(find.byKey(const Key('ar_play_jerash-temple-of-artemis')));
    await tester.pumpAndSettle();
    expect(find.text('jerash-temple-of-artemis'), findsOneWidget);
  });

  testWidgets('the monument route opens the new renderer, not the legacy simulation',
      (tester) async {
    SharedPreferences.setMockInitialValues({});
    final app = AppProvider();
    addTearDown(app.dispose);
    await tester.pumpWidget(ChangeNotifierProvider.value(
      value: app,
      child: const MaterialApp(
        home: ImmersiveEntryScreen(id: 'jerash-nymphaeum'),
      ),
    ));
    for (var i = 0; i < 3; i++) {
      await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 30)));
      await tester.pump();
    }
    expect(find.byType(ImmersiveVisit), findsOneWidget);
    expect(tester.widget<ImmersiveVisit>(find.byType(ImmersiveVisit)).experience.id,
        'jerash-nymphaeum');
    await tester.pumpWidget(const SizedBox());
  });
}
