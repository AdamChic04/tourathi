import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:crypto/crypto.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/ar/ar_experience.dart';
import 'package:tourathi/features/ar/ar_hub_screen.dart';
import 'package:tourathi/features/ar/ar_launcher.dart';
import 'package:tourathi/features/ar/ar_package_store.dart';
import 'package:tourathi/features/ar/ar_platform.dart';
import 'package:tourathi/features/ar/ar_widgets.dart';
import 'package:tourathi/features/ar/immersive_visit.dart';

const temple = LatLng(30.32849, 35.44233);
const amman = LatLng(31.9539, 35.9106);

Map<String, dynamic> remote({
  String id = 'jerash-arch',
  int version = 1,
  String location = 'https://example.com/jerash-arch',
  Map<String, dynamic>? files,
}) => {
  'id': id,
  'placeId': 'jerash-roman-city',
  'name': {'en': 'Arch', 'ar': 'القوس'},
  'confidence': 'mixed',
  'confidenceNote': {'en': 'Note', 'ar': 'ملاحظة'},
  'latitude': 32.27,
  'longitude': 35.89,
  'tracking': 'guided_columns',
  'model': {'version': version, 'file': 'model.glb'},
  'package': {
    'location': location,
    'files':
        files ??
        {
          'model.glb': {
            'bytes': 4,
            'sha256': '${sha256.convert([1, 2, 3, 4])}',
          },
        },
  },
  'sources': [
    {'title': 'Survey'},
  ],
};

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final calls = <MethodCall>[];
  var support = 'supported';

  setUpAll(() async {
    await JordanPlaceSeed.loadBundledPlaces();
    await ArCatalog.load(remote: () async => []);
  });
  setUp(() {
    SharedPreferences.setMockInitialValues({});
    calls.clear();
    support = 'supported';
    ArLauncher.quietPosition = () async => null;
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(ArPlatform.channel, (call) async {
          calls.add(call);
          return switch (call.method) {
            'support' => support,
            'alertsEnabled' => false,
            'enableAlerts' => 'on',
            'openMonument' || 'openViewer' || 'disableAlerts' => true,
            _ => null,
          };
        });
  });

  group('catalog', () {
    test(
      'built-in monuments are complete and use existing destinations',
      () async {
        final root =
            jsonDecode(await rootBundle.loadString(ArCatalog.asset)) as Map;
        expect(ArCatalog.items.length, (root['experiences'] as List).length);
        for (final e in ArCatalog.items) {
          expect(JordanPlaceSeed.places.any((p) => p.id == e.placeId), isTrue);
          for (final ar in [false, true]) {
            for (final text in [
              e.name(ar),
              e.period(ar),
              e.summary(ar),
              e.confidenceNote(ar),
              e.viewingHint(ar),
            ]) {
              expect(text, isNotEmpty);
            }
          }
          final model = e.json['model'] as Map;
          final glb = await rootBundle.load('${e.location}/${model['file']}');
          expect(glb.getUint32(0, Endian.little), 0x46546C67);
          expect(glb.getUint32(8, Endian.little), glb.lengthInBytes);
        }
      },
    );

    test('unsafe or incomplete database entries are ignored', () {
      final bad = [
        remote(location: 'http://example.com/a'),
        remote(id: '../up'),
        remote(files: {}),
        remote(
          files: {
            '../model.glb': {'bytes': 4, 'sha256': 'a' * 64},
          },
        ),
        remote()..remove('confidenceNote'),
        remote()..['published'] = false,
        remote()..['tracking'] = 'gps_only',
        'text',
      ];
      expect(ArCatalog.parse(bad), isEmpty);
      expect(ArCatalog.parse([remote()]), hasLength(1));
    });

    test('a database entry replaces a built-in one only when newer', () {
      final old = ArCatalog.parse([remote(version: 2)]);
      final equal = ArCatalog.parse([remote(version: 2)]);
      final newer = ArCatalog.parse([remote(version: 3)]);
      expect(ArCatalog.merge(old, equal).single, same(old.single));
      expect(ArCatalog.merge(old, newer).single.version, 3);
    });

    test('the bundled list is there at once and the network only adds', () async {
      addTearDown(() async {
        ArCatalog.reset();
        ArCatalog.clock = DateTime.now;
        await ArCatalog.load(remote: () async => []);
      });
      var time = DateTime(2026, 1, 1, 12);
      ArCatalog.clock = () => time;
      ArCatalog.reset();
      var asked = 0;
      final answer = Completer<List<Map<String, dynamic>>>();
      final lengths = <int>[];
      void note() => lengths.add(ArCatalog.items.length);
      ArCatalog.list.addListener(note);
      addTearDown(() => ArCatalog.list.removeListener(note));
      Future<List<Map<String, dynamic>>> offline() async {
        asked++;
        throw const SocketException('offline');
      }

      // The database does not answer, but nobody waits for it.
      final first = await ArCatalog.load(
        remote: () {
          asked++;
          return answer.future;
        },
      ).timeout(const Duration(seconds: 5));
      expect(first, isNotEmpty);
      expect(lengths, [first.length]);
      answer.completeError(const SocketException('offline'));
      await Future<void>.delayed(Duration.zero);

      // Not asked again by every badge, only after five minutes.
      time = time.add(const Duration(minutes: 4));
      await ArCatalog.load(remote: offline);
      expect(asked, 1);
      time = time.add(const Duration(minutes: 2));
      await ArCatalog.load(remote: offline);
      await Future<void>.delayed(Duration.zero);
      expect(asked, 2);
      expect(ArCatalog.items, first);

      time = time.add(const Duration(minutes: 6));
      await ArCatalog.load(remote: () async => [remote()]);
      await Future<void>.delayed(Duration.zero);
      expect(ArCatalog.byId('jerash-arch'), isNotNull);
      expect(lengths, [first.length, first.length + 1]);

      // Once complete, it stays.
      time = time.add(const Duration(hours: 1));
      await ArCatalog.load(remote: offline);
      expect(asked, 2);
    });

    test('numbers in Arabic texts are Arabic', () {
      expect(arDistance(120, true), '١٢٠ م');
      expect(arDistance(2340, true), '٢٫٣ كم');
      expect(arDistance(68200, true), '٦٨ كم');
      expect(arDistance(2340, false), '2.3 km');
      expect(arabicDigits('12.5 ميغابايت.'), '١٢٫٥ ميغابايت.');
    });

    test('governorates have names in both languages', () {
      for (final e in ArCatalog.items) {
        expect(e.governorate(false), isNotEmpty, reason: e.id);
        expect(
          e.governorate(true),
          matches(RegExp(r'^[\u0600-\u06FF ]+$')),
          reason: e.id,
        );
      }
      expect(ArExperience.fromJson(remote()).governorate(true), isEmpty);
    });

    test('finds the monument the visitor is standing at', () {
      expect(ArCatalog.near(temple, ArCatalog.items)?.id, 'petra-great-temple');
      expect(
        ArCatalog.near(const LatLng(30.3222, 35.4517), ArCatalog.items)?.id,
        'petra-treasury',
      );
      expect(
        ArCatalog.near(const LatLng(32.2803, 35.8925), ArCatalog.items)?.id,
        'jerash-nymphaeum',
      );
      expect(ArCatalog.near(amman, ArCatalog.items), isNull);
    });
  });

  group('downloads', () {
    late Directory root;
    setUp(() async => root = await Directory.systemTemp.createTemp('ar_test'));
    tearDown(() async => root.delete(recursive: true));
    final item = ArExperience.fromJson(remote());

    test('are checked, kept and not fetched twice', () async {
      var requests = 0;
      final store = ArPackageStore(
        root: () async => root,
        client: MockClient((request) async {
          requests++;
          expect('${request.url}', 'https://example.com/jerash-arch/model.glb');
          return http.Response.bytes([1, 2, 3, 4], 200);
        }),
      );
      expect(await store.ready(item), isNull);
      double? progress;
      final folder = await store.fetch(item, onProgress: (p) => progress = p);
      expect(progress, 1);
      expect(await File('$folder/model.glb').readAsBytes(), [1, 2, 3, 4]);
      expect(await store.fetch(item), folder);
      expect(requests, 1);
      // A new version replaces the old folder.
      final next = await store.fetch(ArExperience.fromJson(remote(version: 2)));
      expect(next, isNot(folder));
      expect(await Directory(folder).exists(), isFalse);
    });

    test('are refused when damaged, missing or oversized', () async {
      for (final response in [
        http.Response.bytes([9, 9, 9, 9], 200),
        http.Response.bytes([1, 2, 3], 200),
        http.Response.bytes([1, 2, 3, 4, 5], 200),
        http.Response('', 404),
      ]) {
        final store = ArPackageStore(
          root: () async => root,
          client: MockClient((_) async => response),
        );
        await expectLater(
          store.fetch(item),
          throwsA(isA<ArDownloadException>()),
        );
        expect(await store.ready(item), isNull);
      }
    });
  });

  Future<void> pump(
    WidgetTester tester,
    Widget child, {
    bool arabic = false,
  }) async {
    tester.view.physicalSize = const Size(390, 4200);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    final app = AppProvider();
    if (arabic) app.toggleLanguage();
    await tester.pumpWidget(
      ChangeNotifierProvider.value(
        value: app,
        child: MaterialApp.router(
          builder:
              (_, page) => Directionality(
                textDirection: arabic ? TextDirection.rtl : TextDirection.ltr,
                child: page!,
              ),
          routerConfig: GoRouter(
            routes: [
              GoRoute(path: '/', builder: (_, __) => child),
              GoRoute(
                path: '/ar-hub',
                builder:
                    (_, state) =>
                        ArHubScreen(siteId: state.uri.queryParameters['site']),
              ),
            ],
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
  }

  final onAndroid = TargetPlatformVariant.only(TargetPlatform.android);

  testWidgets('without a recognition map, a monument opens its 3D preview', (tester) async {
    ArLauncher.locate = () async => temple;
    await pump(tester, const ArHubScreen(siteId: 'petra-great-temple'));
    await tester.tap(find.byKey(const Key('ar_open_petra-great-temple')));
    await tester.pumpAndSettle();
    final open = calls.singleWhere((c) => c.method == 'openViewer');
    expect(calls.where((c) => c.method == 'openMonument'), isEmpty);
    expect(open.arguments['files'], 'assets/ar/petra-great-temple');
    expect(
      jsonDecode(open.arguments['monument'] as String)['id'],
      'petra-great-temple',
    );
  }, variant: onAndroid);

  testWidgets('far away, it explains and marks camera use as a test', (
    tester,
  ) async {
    ArLauncher.locate = () async => amman;
    await pump(tester, const ArHubScreen());
    await tester.tap(find.byKey(const Key('ar_open_petra-treasury')));
    await tester.pumpAndSettle();
    expect(find.textContaining('km away'), findsOneWidget);
    expect(calls.where((c) => c.method == 'openMonument'), isEmpty);
    await tester.tap(find.text('Try the camera'));
    await tester.pumpAndSettle();
    expect(
      calls.singleWhere((c) => c.method == 'openMonument').arguments['test'],
      isTrue,
    );
  }, variant: onAndroid);

  testWidgets('close by, the visitor decides whether the phone is right', (
    tester,
  ) async {
    // 700 m from the Treasury: usual between the cliffs of the Siq.
    final treasury = ArCatalog.byId('petra-treasury')!;
    ArLauncher.locate =
        () async => LatLng(
          treasury.position.latitude + 700 / 111200,
          treasury.position.longitude,
        );
    await pump(tester, const ArHubScreen(siteId: 'petra-treasury'));
    await tester.tap(find.byKey(const Key('ar_open_petra-treasury')));
    await tester.pumpAndSettle();
    expect(
      find.textContaining('Your phone places you 700 m away.'),
      findsOneWidget,
    );
    await tester.tap(find.text("Yes, I'm here"));
    await tester.pumpAndSettle();
    expect(
      calls.singleWhere((c) => c.method == 'openMonument').arguments['test'],
      isFalse,
    );
    calls.clear();
    // Two kilometres away nobody is asked.
    ArLauncher.locate =
        () async => LatLng(
          treasury.position.latitude + 2000 / 111200,
          treasury.position.longitude,
        );
    await tester.tap(find.byKey(const Key('ar_open_petra-treasury')));
    await tester.pumpAndSettle();
    expect(find.text("Yes, I'm here"), findsNothing);
    expect(find.text('Try the camera'), findsOneWidget);
  }, variant: onAndroid);

  testWidgets('the monuments can be shown for one governorate', (tester) async {
    await pump(tester, const ArHubScreen());
    await tester.ensureVisible(find.byKey(const Key('ar_filter_Mafraq')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('ar_filter_Mafraq')));
    await tester.pumpAndSettle();
    expect(find.byKey(const Key('ar_open_petra-treasury')), findsNothing);
    expect(
      find.byKey(const Key('ar_open_mafraq-umm-al-jimal-barracks')),
      findsOneWidget,
    );
  }, variant: onAndroid);

  testWidgets('a phone without AR gets the 3D model, called what it is', (
    tester,
  ) async {
    support = 'unsupported';
    await pump(tester, const ArHubScreen());
    expect(find.byKey(const Key('ar_unsupported')), findsOneWidget);
    await tester.tap(find.byKey(const Key('ar_open_petra-treasury')));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Open 3D model'));
    await tester.pumpAndSettle();
    expect(calls.where((c) => c.method == 'openMonument'), isEmpty);
    expect(calls.where((c) => c.method == 'openViewer'), hasLength(1));
  }, variant: onAndroid);

  testWidgets('every monument is offered at its place and opens there', (
    tester,
  ) async {
    expect(
      ArCatalog.items.map((s) => s.id).toSet().length,
      ArCatalog.items.length,
    );
    for (final site in ArCatalog.items.toList()) {
      calls.clear();
      expect(
        ArCatalog.forPlace(site.placeId).map((s) => s.id),
        contains(site.id),
      );
      final here = LatLng(
        (site.json['latitude'] as num).toDouble(),
        (site.json['longitude'] as num).toDouble(),
      );
      ArLauncher.locate = () async => here;
      await pump(tester, ArHubScreen(key: ValueKey(site.id), siteId: site.id));
      final open = find.byKey(Key('ar_open_${site.id}'));
      await tester.ensureVisible(open);
      await tester.pumpAndSettle();
      await tester.tap(open);
      if (ImmersiveVisit.supports(site) && !site.hasAutomaticMap) {
        await tester.pump();
        await tester.pump(const Duration(milliseconds: 400));
        expect(find.byType(ImmersiveVisit), findsOneWidget);
        expect(calls.where((c) => c.method == 'openMonument' || c.method == 'openViewer'), isEmpty);
        await tester.pumpWidget(const SizedBox());
        continue;
      }
      await tester.pumpAndSettle();
      if (ImmersiveVisit.supports(site)) {
        expect(find.text('Virtual visit'), findsOneWidget);
        await tester.tap(find.text('Live AR at the monument'));
        await tester.pumpAndSettle();
      }
      final call = calls.singleWhere(
        (c) => c.method == (site.hasAutomaticMap ? 'openMonument' : 'openViewer'),
        orElse: () => fail('${site.id} did not open'),
      );
      expect(call.arguments['files'], 'assets/ar/${site.id}');
      await tester.pumpWidget(const SizedBox());
    }
  }, variant: onAndroid);

  test('one monument can belong to two places', () {
    expect(
      ArCatalog.forPlace('amman-qasr-al-abd').single.id,
      'amman-qasr-al-abd',
    );
    expect(
      ArCatalog.forPlace('amman-iraq-al-amir').single.id,
      'amman-qasr-al-abd',
    );
  });

  testWidgets('Jerash offers the Nymphaeum', (tester) async {
    expect(
      ArCatalog.forPlace('jerash-roman-city').map((s) => s.id),
      contains('jerash-nymphaeum'),
    );
    ArLauncher.locate = () async => const LatLng(32.2803, 35.8925);
    await pump(tester, const ArHubScreen(siteId: 'jerash-nymphaeum'));
    await tester.tap(find.byKey(const Key('ar_open_jerash-nymphaeum')));
    await tester.pumpAndSettle();
    expect(find.text('Virtual visit'), findsOneWidget);
    await tester.tap(find.text('Live AR at the monument'));
    await tester.pumpAndSettle();
    final open = calls.singleWhere((c) => c.method == 'openMonument');
    expect(open.arguments['files'], 'assets/ar/jerash-nymphaeum');
  }, variant: onAndroid);

  testWidgets('Amman Citadel offers the Temple of Hercules', (tester) async {
    expect(
      ArCatalog.forPlace('amman-citadel').map((s) => s.id),
      contains('amman-temple-of-hercules'),
    );
    ArLauncher.locate = () async => const LatLng(31.9539, 35.9353);
    await pump(tester, const ArHubScreen(siteId: 'amman-temple-of-hercules'));
    await tester.tap(find.byKey(const Key('ar_open_amman-temple-of-hercules')));
    await tester.pumpAndSettle();
    final open = calls.singleWhere((c) => c.method == 'openMonument');
    expect(open.arguments['files'], 'assets/ar/amman-temple-of-hercules');
  }, variant: onAndroid);

  testWidgets('Petra offers Qasr al-Bint next to the other two', (
    tester,
  ) async {
    expect(
      ArCatalog.forPlace('maan-petra').map((s) => s.id),
      containsAll([
        'petra-great-temple',
        'petra-treasury',
        'petra-qasr-al-bint',
      ]),
    );
    // The Great Temple is close by: each visitor gets the monument they stand at.
    expect(
      ArCatalog.near(const LatLng(30.32985, 35.44028), ArCatalog.items)?.id,
      'petra-qasr-al-bint',
    );
    ArLauncher.locate = () async => const LatLng(30.32985, 35.44028);
    await pump(tester, const ArHubScreen(siteId: 'petra-qasr-al-bint'));
    await tester.tap(find.byKey(const Key('ar_open_petra-qasr-al-bint')));
    await tester.pumpAndSettle();
    final open = calls.singleWhere((c) => c.method == 'openMonument');
    expect(open.arguments['files'], 'assets/ar/petra-qasr-al-bint');
  }, variant: onAndroid);

  testWidgets('Umm Al Jimal offers the West Church next to the Barracks', (
    tester,
  ) async {
    final site = ArCatalog.forPlace(
      'mafraq-umm-al-jimal',
    ).singleWhere((s) => s.id == 'mafraq-umm-al-jimal-west-church');
    const spot = LatLng(32.328693, 36.367777);
    expect(ArCatalog.near(spot, ArCatalog.items)?.id, site.id);
    ArLauncher.locate = () async => spot;
    await pump(tester, ArHubScreen(siteId: site.id));
    await tester.ensureVisible(find.byKey(Key('ar_open_${site.id}')));
    await tester.tap(find.byKey(Key('ar_open_${site.id}')));
    await tester.pumpAndSettle();
    final open = calls.singleWhere((c) => c.method == 'openViewer');
    expect(open.arguments['files'], 'assets/ar/${site.id}');
  }, variant: onAndroid);

  testWidgets('Umm Al Jimal offers the Barracks', (tester) async {
    final site = ArCatalog.forPlace(
      'mafraq-umm-al-jimal',
    ).singleWhere((s) => s.id == 'mafraq-umm-al-jimal-barracks');
    expect(
      ArCatalog.near(const LatLng(32.32478, 36.36832), ArCatalog.items)?.id,
      site.id,
    );
    ArLauncher.locate = () async => const LatLng(32.32478, 36.36832);
    await pump(tester, ArHubScreen(siteId: site.id));
    await tester.tap(find.byKey(Key('ar_open_${site.id}')));
    await tester.pumpAndSettle();
    final open = calls.singleWhere((c) => c.method == 'openViewer');
    expect(open.arguments['files'], 'assets/ar/${site.id}');
  }, variant: onAndroid);

  testWidgets('alerts stay off until the visitor agrees', (tester) async {
    await pump(tester, const ArHubScreen());
    await tester.scrollUntilVisible(
      find.byKey(const Key('ar_alerts')),
      300,
      scrollable: find.byType(Scrollable).first,
    );
    await tester.ensureVisible(find.byKey(const Key('ar_alerts')));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('ar_alerts')));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Not now'));
    await tester.pumpAndSettle();
    expect(calls.where((c) => c.method == 'enableAlerts'), isEmpty);
    await tester.tap(find.byKey(const Key('ar_alerts')));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Continue'));
    await tester.pumpAndSettle();
    final sites =
        jsonDecode(
              calls
                      .singleWhere((c) => c.method == 'enableAlerts')
                      .arguments['sites']
                  as String,
            )
            as List;
    expect(sites.map((s) => s['id']), ArCatalog.items.where((e) => e.hasAutomaticMap).map((e) => e.id));
    // The alert speaks the language that is chosen when it appears.
    expect((sites.first as Map)['title'], {
      'en': startsWith('See '),
      'ar': startsWith('اكتشف'),
    });
    expect((sites.first as Map)['body'].keys, ['en', 'ar']);
    // Android accepts at most 100 areas for each app.
    expect(sites.length, inInclusiveRange(1, 100));
    expect(
      tester.widget<SwitchListTile>(find.byKey(const Key('ar_alerts'))).value,
      isTrue,
    );
  }, variant: onAndroid);

  testWidgets('the banner appears only at a monument and opens it', (
    tester,
  ) async {
    ArLauncher.quietPosition = () async => amman;
    await pump(tester, const Scaffold(body: ArNearbyBanner()));
    expect(find.byKey(const Key('ar_nearby_banner')), findsNothing);
    await tester.pumpWidget(const SizedBox());
    ArLauncher.quietPosition = () async => ArCatalog.byId('jerash-nymphaeum')!.position;
    await pump(tester, const Scaffold(body: ArNearbyBanner()));
    // The catalog was loaded outside this test's fake clock.
    await tester.runAsync(() => Future<void>.delayed(Duration.zero));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('ar_nearby_banner')));
    await tester.pumpAndSettle();
    expect(find.byType(ArHubScreen), findsOneWidget);
  }, variant: onAndroid);

  testWidgets('tapping an alert opens its monument', (tester) async {
    await pump(tester, const Scaffold(body: ArNearbyBanner()));
    ArPlatform.openedSite.value = 'petra-treasury';
    await tester.pumpAndSettle();
    expect(
      tester.widget<ArHubScreen>(find.byType(ArHubScreen)).siteId,
      'petra-treasury',
    );
    expect(ArPlatform.openedSite.value, isNull);
  }, variant: onAndroid);

  testWidgets('Arabic hub fits a narrow phone', (tester) async {
    await pump(tester, const ArHubScreen(), arabic: true);
    await tester.scrollUntilVisible(
      find.text('المعبد الكبير، البتراء'),
      300,
      scrollable: find.byType(Scrollable).first,
    );
    expect(find.text('المعبد الكبير، البتراء'), findsOneWidget);
    expect(tester.takeException(), isNull);
  }, variant: onAndroid);

  testWidgets(
    'other platforms are told AR needs Android',
    (tester) async {
      await pump(tester, const ArHubScreen());
      expect(find.byKey(const Key('ar_unsupported')), findsOneWidget);
      expect(find.byKey(const Key('ar_alerts')), findsNothing);
      await tester.tap(find.byKey(const Key('ar_open_petra-treasury')));
      await tester.pump();
      expect(find.textContaining('Android phone'), findsOneWidget);
      expect(calls, isEmpty);
    },
    variant: TargetPlatformVariant.only(TargetPlatform.iOS),
  );
}
