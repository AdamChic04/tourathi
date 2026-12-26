import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/features/ar/simulation/ar_simulation.dart';
import 'package:tourathi/features/ar/simulation/ar_simulation_list_screen.dart';
import 'package:tourathi/features/ar/simulation/ar_simulation_screen.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  // Loaded once in real time, because widget tests use a fake clock.
  setUpAll(() async {
    await ArSimulation.load();
  });

  setUp(() => SharedPreferences.setMockInitialValues({}));

  Future<void> open(
    WidgetTester tester, {
    bool arabic = false,
    Size size = const Size(390, 800),
    String at = '/',
  }) async {
    tester.view.physicalSize = size;
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    final app = AppProvider();
    if (app.isArabic != arabic) app.toggleLanguage();
    final router = GoRouter(
      initialLocation: at,
      routes: [
        GoRoute(path: '/', builder: (_, _) => const ArSimulationListScreen()),
        GoRoute(
          path: '/ar-simulation/:id',
          builder: (_, s) => ArSimulationScreen(id: s.pathParameters['id']!),
        ),
      ],
    );
    await tester.pumpWidget(
      ChangeNotifierProvider.value(
        value: app,
        child: MaterialApp.router(
          routerConfig: router,
          builder:
              (_, child) => Directionality(
                textDirection: arabic ? TextDirection.rtl : TextDirection.ltr,
                child: child!,
              ),
        ),
      ),
    );
    // The files load in real time, not in the test's own clock.
    for (var i = 0; i < 3; i++) {
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 30)),
      );
      await tester.pump();
    }
    if (at == '/') {
      expect(find.byKey(const ValueKey('jerash-nymphaeum')), findsOneWidget);
    }
  }

  test(
    'every simulation has its photo, card, model and photo credit',
    () async {
      final items = await ArSimulation.load();
      expect(items.map((s) => s.id).toSet(), ArSimulation.ids);
      expect(items.length, ArSimulation.ids.length);
      for (final s in items) {
        expect(File(s.card).existsSync(), isTrue, reason: s.card);
        expect(s.photoBy, isNotEmpty);
        expect(
          s.licence,
          matches(RegExp(r'^(CC BY(-SA)? \d|CC0|Public domain)')),
        );
        expect(s.photoPage.host, 'commons.wikimedia.org');
        expect(s.note(true), isNot(s.note(false)));
      }
    },
  );

  test('each page is complete, offline and in both languages', () async {
    // The files as packed for this run: the ones on disk may be rebuilt meanwhile.
    Future<List<int>> packed(String path) async =>
        (await rootBundle.load(path)).buffer.asUint8List();
    for (final s in await ArSimulation.load()) {
      for (final ar in [false, true]) {
        final html = (await s.page(ar)).build();
        expect(html, isNot(contains('/*DEMO*/')));
        final line = html
            .split('\n')
            .firstWhere((l) => l.contains('const DEMO = '));
        final start = line.indexOf('{');
        final data =
            jsonDecode(line.substring(start, line.lastIndexOf('}') + 1)) as Map;
        expect(data['ar'], ar);
        final photo = base64Decode((data['photo'] as String).split(',').last);
        expect(
          photo,
          await packed('assets/ar_demo/${s.id}.webp'),
          reason: s.id,
        );
        expect(
          base64Decode(data['model'] as String),
          await packed('assets/ar/${s.id}/model.glb'),
          reason: s.id,
        );
        expect(data['parts'], isNotEmpty);
        // Nothing on the page may be fetched from the internet.
        expect(html, isNot(matches(RegExp(r'''(src|href)=["']https?:'''))));
      }
    }
  });

  test('the bundled viewer uses virtual controls without field prompts', () async {
    final html = await rootBundle.loadString('assets/ar_demo/page.html');
    final template = File('tools/ar/app_demo_template.html').readAsStringSync();
    for (final source in [html, template]) {
      expect(source, contains('Play simulation'));
      expect(source, contains('تشغيل المحاكاة'));
      expect(source, contains('startPreview'));
      for (final prompt in [
        'Move the phone slowly',
        'walk a few steps',
        'hold steady',
        'Hold still',
        'حرّك الهاتف',
        'ثبّت الهاتف',
      ]) {
        expect(source, isNot(contains(prompt)), reason: prompt);
      }
    }
  });

  test('bundled narration describes virtual views in both languages', () async {
    final sites = jsonDecode(
      await rootBundle.loadString('assets/ar_demo/sites.json'),
    ) as List;
    for (final site in sites.cast<Map<String, dynamic>>()) {
      final captions = site['site']['captions'] as Map<String, dynamic>;
      final start = captions['start'] as Map<String, dynamic>;
      expect(start['title']['en'], 'Preparing the scene');
      expect(start['title']['ar'], isNotEmpty);
      final narration = jsonEncode({
        'note': site['note'],
        for (final key in ['start', 'find', 'mark', 'spot', 'check'])
          if (captions.containsKey(key)) key: captions[key],
      });
      for (final prompt in [
        'camera opens',
        'camera picture',
        'at the site',
        'visitor lines up',
        'tested on a phone',
        'تُفتح الكاميرا',
        'في الموقع',
      ]) {
        expect(narration, isNot(contains(prompt)), reason: site['id']);
      }
    }
  });

  testWidgets('the simulation keeps the phone upright while it is open', (
    tester,
  ) async {
    final original = ArSimulationScreen.viewBuilder;
    addTearDown(() => ArSimulationScreen.viewBuilder = original);
    ArSimulationScreen.viewBuilder = (_) => const Text('playing');
    final asked = <Object?>[];
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(
      SystemChannels.platform,
      (call) async {
        if (call.method == 'SystemChrome.setPreferredOrientations') {
          asked.add(call.arguments);
        }
        return null;
      },
    );
    addTearDown(
      () => tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(
        SystemChannels.platform,
        null,
      ),
    );
    await open(tester, at: '/ar-simulation/jerash-nymphaeum');
    expect(asked, [
      ['DeviceOrientation.portraitUp'],
    ]);
    await tester.pumpWidget(const SizedBox());
    expect(asked.last, isEmpty);
  });

  testWidgets(
    'the list offers every simulation and plays the chosen one, labelled',
    (tester) async {
      final original = ArSimulationScreen.viewBuilder;
      addTearDown(() => ArSimulationScreen.viewBuilder = original);
      String? shown;
      ArSimulationScreen.viewBuilder = (page) {
        shown = page.build();
        return const Text('playing');
      };
      await open(
        tester,
        size: Size(480, 900 + 700.0 * ArSimulation.ids.length),
      );
      for (final id in ArSimulation.ids) {
        expect(find.byKey(Key('ar_play_$id')), findsOneWidget, reason: id);
      }
      await tester.tap(find.byKey(Key('ar_play_${ArSimulation.ids.last}')));
      await tester.pump();
      await tester.pump(const Duration(seconds: 1));
      expect(find.byKey(const Key('ar_simulation_label')), findsOneWidget);
      expect(
        find.text('Simulation on a real photo, not a live camera'),
        findsOneWidget,
      );
      for (var i = 0; i < 40 && shown == null; i++) {
        await tester.runAsync(
          () => Future<void>.delayed(const Duration(milliseconds: 50)),
        );
        await tester.pump();
      }
      expect(find.text('playing'), findsOneWidget);
      expect(shown, contains('const DEMO = {'));
    },
  );

  testWidgets('the list can show one governorate', (tester) async {
    await open(tester, size: Size(480, 900 + 700.0 * ArSimulation.ids.length));
    final all = await tester.runAsync(ArSimulation.load) ?? [];
    await tester.ensureVisible(find.byKey(const Key('ar_filter_Mafraq')));
    await tester.pump();
    await tester.tap(find.byKey(const Key('ar_filter_Mafraq')));
    await tester.pump();
    for (final s in all) {
      expect(
        find.byKey(Key('ar_play_${s.id}')),
        s.governorate(false) == 'Mafraq' ? findsOneWidget : findsNothing,
        reason: s.id,
      );
    }
    await tester.ensureVisible(find.byKey(const Key('ar_filter_all')));
    await tester.pump();
    await tester.tap(find.byKey(const Key('ar_filter_all')));
    await tester.pump();
    expect(find.byIcon(Icons.play_arrow_rounded), findsNWidgets(all.length));
  });

  testWidgets('the gallery explains that no camera or site visit is needed', (
    tester,
  ) async {
    await open(tester);
    expect(
      find.textContaining('No camera or site visit is needed.'),
      findsOneWidget,
    );
    expect(find.byKey(const Key('ar_live_link')), findsNothing);
  });

  for (final arabic in [false, true]) {
    testWidgets('fits a small phone, ${arabic ? 'Arabic' : 'English'}', (
      tester,
    ) async {
      await open(tester, arabic: arabic, size: const Size(320, 640));
      expect(
        find.textContaining(
          arabic ? 'لا تحتاج إلى كاميرا' : 'No camera or site visit is needed.',
        ),
        findsOneWidget,
      );
      await tester.scrollUntilVisible(
        find.byKey(
          ValueKey((await tester.runAsync(ArSimulation.load))!.last.id),
        ),
        900,
        maxScrolls: 100,
        scrollable: find.byType(Scrollable).first,
      );
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('changing the monument and language reloads the simulation', (
    tester,
  ) async {
    final original = ArSimulationScreen.viewBuilder;
    addTearDown(() => ArSimulationScreen.viewBuilder = original);
    ArSimulationScreen.viewBuilder =
        (page) => Text('playing ${page.id} ${page.facts['ar']}');
    final app = AppProvider();
    final id = ValueNotifier<String>('jerash-nymphaeum');
    addTearDown(id.dispose);
    addTearDown(app.dispose);
    await tester.pumpWidget(
      ChangeNotifierProvider.value(
        value: app,
        child: MaterialApp(
          home: ValueListenableBuilder<String>(
            valueListenable: id,
            builder: (_, value, _) => ArSimulationScreen(id: value),
          ),
        ),
      ),
    );

    Future<void> waitFor(String text) async {
      for (var i = 0; i < 60 && find.text(text).evaluate().isEmpty; i++) {
        await tester.runAsync(
          () => Future<void>.delayed(const Duration(milliseconds: 50)),
        );
        await tester.pump();
      }
      expect(find.text(text), findsOneWidget);
    }

    await waitFor('playing jerash-nymphaeum false');
    id.value = 'petra-treasury';
    await tester.pump();
    await waitFor('playing petra-treasury false');
    app.toggleLanguage();
    await tester.pump();
    await waitFor('playing petra-treasury true');
    expect(find.text('playing jerash-nymphaeum false'), findsNothing);
    await tester.pumpWidget(const SizedBox());
  });

  testWidgets('an unknown simulation says so instead of loading forever', (
    tester,
  ) async {
    await open(tester, at: '/ar-simulation/nowhere');
    await tester.pump(const Duration(milliseconds: 100));
    await tester.runAsync(
      () => Future<void>.delayed(const Duration(milliseconds: 100)),
    );
    await tester.pump();
    expect(find.text('Try again'), findsOneWidget);
  });
}
