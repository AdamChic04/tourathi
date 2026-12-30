import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'package:tourathi/core/i18n/languages.dart';
import 'package:tourathi/core/i18n/translate.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/account/privacy_policy_screen.dart';
import 'package:tourathi/features/ai_planner/ai_planner_screen.dart';
import 'package:tourathi/features/ai_planner/my_plans_screen.dart';
import 'package:tourathi/features/auth/auth_screen.dart';
import 'package:tourathi/features/explore/explore_screen.dart';
import 'package:tourathi/features/food/dish_guide_screen.dart';
import 'package:tourathi/features/food/taste_jordan_screen.dart';
import 'package:tourathi/features/jordan_pass/jordan_pass_screen.dart';
import 'package:tourathi/features/language/language_screen.dart';
import 'package:tourathi/features/market/marketplace_screen.dart';
import 'package:tourathi/features/market/product_form.dart';
import 'package:tourathi/features/market/seller_portal.dart';
import 'package:tourathi/features/market/shop_form.dart';
import 'package:tourathi/features/near_me/near_me_screen.dart';
import 'package:tourathi/features/offline_trip/offline_pack_screen.dart';
import 'package:tourathi/features/passport/jordan_passport_screen.dart';
import 'package:tourathi/features/place_details/place_details_screen.dart';
import 'package:tourathi/features/portals/organizer_discovery_screen.dart';
import 'package:tourathi/features/rewards/adventure_rewards_screen.dart';
import 'package:tourathi/features/safety/emergency_safety_screen.dart';
import 'package:tourathi/features/shell/main_shell.dart';
import 'package:tourathi/features/shell/more_screen.dart';
import 'package:tourathi/features/travel_tools/fair_prices_screen.dart';
import 'package:tourathi/features/travel_tools/road_trip_screen.dart';

List<dynamic> _file(String code) =>
    jsonDecode(File('assets/i18n/$code.json').readAsStringSync()) as List;

Set<String> _slots(String s) => {
  for (final m in RegExp(r'\{\d\}').allMatches(s)) m[0]!,
};

/// Loads the real words of [code], which does not finish inside a test's clock.
Future<void> _use(WidgetTester tester, String code) async {
  final done = await tester.runAsync(() => AppWords.use(appLanguageFor(code)!));
  expect(done, isTrue, reason: code);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await JordanPlaceSeed.loadBundledPlaces();
    await Supabase.initialize(
      url: 'http://localhost:54321',
      publishableKey: 'tourathi-local-test-key',
      httpClient: MockClient(
        (r) async => http.Response(
          '[]',
          200,
          headers: {'content-type': 'application/json'},
          request: r,
        ),
      ),
    );
  });
  setUp(() => SharedPreferences.setMockInitialValues({}));
  tearDown(() => AppWords.use(appLanguages.first));

  // A computer once wrote "turn right" for "turn left".
  test('opposite words differ in every language', () {
    const opposites = [
      ('Turn left', 'Turn right'),
      ('Keep left', 'Keep right'),
      ('Turn sharply left', 'Turn sharply right'),
      ('Likely open now', 'Likely closed now'),
      ('Delete', 'Cancel'),
      ('Accept', 'Decline'),
      ('Confirmed', 'Declined'),
      ('Pending', 'Declined'),
      ('Block', 'Unblock'),
      ('posts', 'followers'),
      ('followers', 'following'),
    ];
    final en = _file('en').cast<String>();
    for (final l in appLanguages.where((l) => !l.builtIn)) {
      final to = _file(l.code);
      for (final (a, b) in opposites) {
        expect(en, containsAll([a, b]));
        final x = to[en.indexOf(a)] ?? a, y = to[en.indexOf(b)] ?? b;
        expect(x, isNot(y), reason: '${l.code}: $a / $b');
      }
    }
  });

  // The value already says "35 JOD": no other money next to it.
  test('prices and distances get no second unit', () {
    final en = _file('en').cast<String>();
    for (final l in appLanguages.where((l) => !l.builtIn)) {
      final to = _file(l.code);
      for (final s in [
        'The pass saves you {0}',
        'Paying at each gate is {0} cheaper',
      ]) {
        final t = to[en.indexOf(s)] as String? ?? s;
        expect(
          t.toLowerCase(),
          isNot(
            matches(
              RegExp(r'euro|€|dolar|dollar|rupee|रुप|\{0\} টাকা|ரூபா|రూపా'),
            ),
          ),
          reason: l.code,
        );
      }
    }
  });

  test('every language file fits the English list', () {
    final en = _file('en').cast<String>();
    expect(en.toSet(), hasLength(en.length));
    for (final l in appLanguages.where((l) => !l.builtIn)) {
      final to = _file(l.code);
      expect(to, hasLength(en.length), reason: l.code);
      for (final (i, text) in to.indexed) {
        if (text == null) continue;
        expect(
          _slots(text as String),
          _slots(en[i]),
          reason: '${l.code}: ${en[i]}',
        );
      }
    }
    final files = Directory('assets/i18n').listSync().length;
    expect(files, appLanguages.length - 1, reason: 'a file nobody offers');
  });

  test('emergency numbers and allergy words are right in every language', () {
    final en = _file('en').cast<String>();
    const allergies = ['Dairy', 'Eggs', 'Wheat', 'Nuts', 'Sesame'];
    for (final l in appLanguages.where((l) => !l.builtIn)) {
      final to = _file(l.code);
      for (final word in allergies) {
        expect(to[en.indexOf(word)], isNotNull, reason: '${l.code} $word');
      }
      for (final (i, text) in en.indexed) {
        if (!text.contains('911') || to[i] == null) continue;
        expect(to[i], contains('911'), reason: '${l.code}: $text');
      }
    }
  });

  test('phone settings lead to the right language', () {
    expect(appLanguageFor('fr-CA')?.code, 'fr');
    expect(appLanguageFor('zh-Hans-CN')?.code, 'zh');
    expect(appLanguageFor('zh_TW')?.code, 'zh-Hant');
    expect(appLanguageFor('ar-JO')?.code, 'ar');
    expect(appLanguageFor('xx'), isNull);
    expect(appLanguageFor(null), isNull);
  });

  testWidgets('texts and numbers appear in the chosen language', (
    tester,
  ) async {
    expect(tr('{0} places', [7]), '7 places');
    await _use(tester, 'fr');
    expect(tr('Settings'), 'Paramètres');
    expect(tr('{0} places', [7]), '7 lieux');
    expect(tr('Something nobody translated'), 'Something nobody translated');
    expect(trSafe('Nuts'), 'Fruits à coque');
    await _use(tester, 'en');
    expect(tr('Settings'), 'Settings');
  });

  testWidgets('a language that cannot be read changes nothing', (tester) async {
    await _use(tester, 'de');
    final done = await tester.runAsync(
      () => AppWords.use(const AppLanguage('none', 'None', 'None')),
    );
    expect(done, isFalse);
    expect(tr('Settings'), 'Einstellungen');
  });

  testWidgets('the language page changes the app and is searchable', (
    tester,
  ) async {
    final app = AppProvider();
    await tester.pumpWidget(_host(app, const LanguageScreen()));
    await tester.pumpAndSettle();
    await tester.enterText(find.byKey(const Key('language_search')), 'span');
    await tester.pump();
    expect(find.byKey(const ValueKey('language_es')), findsOneWidget);
    expect(find.byKey(const ValueKey('language_fr')), findsNothing);
    await tester.runAsync(() async {
      await tester.tap(find.byKey(const ValueKey('language_es')));
      await Future<void>.delayed(const Duration(milliseconds: 300));
    });
    await tester.pumpAndSettle();
    expect(app.language.code, 'es');
    expect(find.text('Idioma'), findsOneWidget);
    final prefs = await SharedPreferences.getInstance();
    expect(prefs.getString('tourathi.language'), 'es');
  });

  // Long and wide words on a small phone must not run out of their boxes.
  for (final code in ['de', 'ru', 'zh', 'tr', 'ja', 'fa', 'hi', 'pl']) {
    testWidgets('pages fit a small phone in $code', (tester) async {
      tester.view.physicalSize = const Size(360, 740);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.reset);
      final app = AppProvider();
      await tester.pump();
      await tester.runAsync(() => app.setLanguage(appLanguageFor(code)!));
      final wrong = <String>[];
      for (final page in const <Widget>[
        MainShell(),
        ExploreScreen(),
        AiPlannerScreen(),
        MyPlansScreen(),
        AuthScreen(isSignUp: true),
        TasteJordanScreen(),
        NearMeScreen(),
        OfflinePackScreen(),
        JordanPassportScreen(),
        PlaceDetailsScreen(placeId: 'maan-petra'),
        OrganizerDiscoveryScreen(),
        AdventureRewardsScreen(),
        EmergencySafetyScreen(),
        RoadTripScreen(),
        MoreScreen(),
        SellerPortal(),
        ProductFormScreen(),
        ShopFormScreen(),
        MarketplaceScreen(),
        AuthScreen(isSignUp: true, portal: 'seller'),
        LanguageScreen(),
        DishGuideScreen(),
        JordanPassScreen(),
        FairPricesScreen(),
        PrivacyPolicyScreen(),
      ]) {
        await tester.pumpWidget(_host(app, page));
        await tester.pump(const Duration(milliseconds: 400));
        final error = tester.takeException();
        if (error != null) wrong.add('$page: ${'$error'.split('\n').first}');
      }
      expect(wrong, isEmpty);
      await tester.pumpWidget(const SizedBox());
      await tester.pump(const Duration(seconds: 30));
    });
  }
}

Widget _host(AppProvider app, Widget page) => ChangeNotifierProvider.value(
  value: app,
  child: MaterialApp(
    localizationsDelegates: const [
      GlobalMaterialLocalizations.delegate,
      GlobalWidgetsLocalizations.delegate,
      GlobalCupertinoLocalizations.delegate,
    ],
    supportedLocales: const [Locale('en')],
    home: page,
  ),
);
