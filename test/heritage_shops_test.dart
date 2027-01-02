import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/food/restaurant_directory.dart';
import 'package:tourathi/data/heritage_shops.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/food/home_food.dart';
import 'package:tourathi/features/market/heritage_shops.dart';
import 'package:tourathi/features/market/seller_research.dart';

final _leads = [
  {
    'id': 'a',
    'kind': 'food',
    'number': 1,
    'name': 'Um Test kitchen',
    'status': 'Hold',
    'governorate': 'Irbid',
    'site': '',
    'summary': 'Home-made cheese',
    'to_check': 'Licence',
    'last_post': null,
    'area_ar': 'إربد',
    'note_ar': 'جبنة',
    'sources': ['https://example.test/kitchen'],
    'shown': false,
    'contact': 'new',
    'admin_note': '',
  },
  {
    'id': 'b',
    'kind': 'shop',
    'number': 2,
    'name': 'Test bazaar',
    'status': 'Entrance',
    'governorate': 'Jerash',
    'site': 'Jerash',
    'summary': 'Gifts',
    'to_check': '',
    'last_post': null,
    'area_ar': '',
    'note_ar': '',
    'sources': <String>[],
    'shown': true,
    'contact': 'new',
    'admin_note': '',
  },
];

final _kitchens = [
  for (final (n, area) in const [(1, 'Irbid'), (7, 'Aqaba')])
    {
      'number': n,
      'name': 'Kitchen $n',
      'name_ar': 'مطبخ $n',
      'governorate': area,
      'about': 'Cheese made at home.',
      'about_ar': 'جبنة بيتية.',
      'last_post': n == 1 ? '2026-10-04' : null,
      'sources': ['https://www.example.test/$n'],
      'published': true,
    },
];

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final sent = <Object?>[];

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await JordanPlaceSeed.loadBundledPlaces();
    await HeritageShop.load();
    await Supabase.initialize(
      url: 'http://localhost:54321',
      publishableKey: 'tourathi-local-test-key',
      httpClient: MockClient((r) async {
        if (r.method == 'PATCH') sent.add(jsonDecode(r.body));
        return http.Response(
          jsonEncode(
            r.method == 'PATCH'
                ? {'id': 'a'}
                : r.url.path.endsWith('home_food')
                ? _kitchens
                : _leads,
          ),
          200,
          headers: {'content-type': 'application/json; charset=utf-8'},
          request: r,
        );
      }),
    );
  });

  Future<void> show(WidgetTester tester, Widget page) async {
    tester.view.physicalSize = const Size(430, 9000);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: MaterialApp(home: page),
      ),
    );
    // The list was read outside the test's own clock.
    await tester.runAsync(
      () => Future<void>.delayed(const Duration(milliseconds: 40)),
    );
    await tester.pumpAndSettle();
  }

  test('every gift shop is complete and has a source', () async {
    final shops = await HeritageShop.load();
    expect(shops.length, 41);
    expect({for (final s in shops) s.number}.length, 41);
    final arabic = RegExp('[\u0600-\u06FF]');
    for (final s in shops) {
      expect(['inside', 'venue', 'entrance', 'nearby'], contains(s.where));
      expect(jordanAreas.map((a) => a.$1), contains(s.area));
      expect(s.nameAr, matches(arabic));
      expect(s.textAr, matches(arabic));
      expect(s.name, isNot(matches(arabic)));
      expect(s.sources, isNotEmpty);
      expect(s.sources.every((u) => u.isScheme('https')), isTrue);
    }
    // Closed, unconfirmed or disputed in the report: never for travelers.
    expect(
      shops.map((s) => s.number).toSet().intersection({27, 28, 29, 55, 61}),
      isEmpty,
    );
  });

  test('the public project holds no home kitchen from the research', () {
    final text = File(HeritageShop.assetPath).readAsStringSync();
    expect(jsonDecode(text), isA<Map>().having((m) => m.length, 'parts', 1));
    expect(
      Directory('supabase')
          .listSync(recursive: true)
          .whereType<File>()
          .where((f) => f.path.endsWith('.sql'))
          .any(
            (f) => RegExp(
              r'insert into public\.(vendor_leads|home_food)',
            ).hasMatch(f.readAsStringSync()),
          ),
      isFalse,
    );
  });

  testWidgets('travelers choose a governorate', (tester) async {
    await show(
      tester,
      const Scaffold(body: SingleChildScrollView(child: HeritageShopsList())),
    );
    expect(find.text('Petra Museum Shop'), findsOneWidget);
    await tester.tap(find.widgetWithText(ChoiceChip, 'Jerash'));
    await tester.pumpAndSettle();
    expect(find.text('Petra Museum Shop'), findsNothing);
    expect(find.text('Salsabil Oriental Gifts'), findsOneWidget);
  });

  testWidgets('a place shows its own shops only', (tester) async {
    Widget page(String id) => Scaffold(
      body: PlaceShops(
        placeId: id,
        frame: (title, child) => Column(children: [Text(title), child]),
      ),
    );
    await show(tester, page('amman-citadel'));
    expect(find.text('Gift and craft shops'), findsOneWidget);
    expect(find.text('Dar Ne’meh'), findsOneWidget);
    await show(tester, const SizedBox());
    await show(tester, page('amman-hashem'));
    expect(find.text('Gift and craft shops'), findsNothing);
  });

  testWidgets('travelers find home kitchens by city', (tester) async {
    await show(tester, const HomeFoodScreen());
    expect(find.text('Irbid · Last post: 2026-10-04'), findsOneWidget);
    expect(find.text('example.test'), findsNWidgets(2));
    await tester.tap(find.widgetWithText(ChoiceChip, 'Aqaba'));
    await tester.pumpAndSettle();
    expect(find.text('Kitchen 1'), findsNothing);
    expect(find.text('Kitchen 7'), findsOneWidget);
  });

  testWidgets('an administrator finds a kitchen and notes the contact', (
    tester,
  ) async {
    await show(tester, const SellerResearchScreen());
    expect(find.text('Home food (1)'), findsOneWidget);
    expect(find.text('2. Test bazaar'), findsNothing);
    await tester.enterText(find.byKey(const Key('research_search')), 'إربد');
    await tester.pumpAndSettle();
    await tester.tap(find.text('1. Um Test kitchen'));
    await tester.pumpAndSettle();
    expect(find.text('Still to check: Licence'), findsOneWidget);
    await tester.tap(find.widgetWithText(ChoiceChip, 'Agreed').last);
    await tester.pumpAndSettle();
    expect(sent, [
      {'contact': 'agreed'},
    ]);
    expect(find.text('Irbid · Hold · Agreed'), findsOneWidget);
    await tester.tap(find.byType(Switch));
    await tester.pumpAndSettle();
    expect(sent.last, {'published': false});
    expect(tester.widget<Switch>(find.byType(Switch)).value, isFalse);
    await tester.enterText(find.byKey(const Key('research_search')), '');
    await tester.tap(find.text('Heritage shops (1)'));
    await tester.pumpAndSettle();
    expect(find.text('2. Test bazaar'), findsOneWidget);
  });
}
