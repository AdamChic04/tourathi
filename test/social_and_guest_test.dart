import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'package:tourathi/core/auth/guest_data.dart';
import 'package:tourathi/core/auth/sign_in_gate.dart';
import 'package:tourathi/core/opening_hours.dart';
import 'package:tourathi/core/phone_number.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/food/restaurant_directory.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/account/account_screen.dart';
import 'package:tourathi/features/account/privacy_policy_screen.dart';
import 'package:tourathi/features/food/restaurants_tab.dart';
import 'package:tourathi/features/food/taste_jordan_screen.dart';
import 'package:tourathi/features/jordan_pass/jordan_pass.dart';
import 'package:tourathi/features/jordan_pass/jordan_pass_screen.dart';
import 'package:tourathi/features/near_me/near_me_screen.dart';
import 'package:tourathi/features/offline_trip/offline_trip.dart';
import 'package:tourathi/features/portals/role_portal.dart';
import 'package:tourathi/features/shell/main_shell.dart';
import 'package:tourathi/features/social/chat_screens.dart';
import 'package:tourathi/features/social/feed_screen.dart';
import 'package:tourathi/features/social/social_repository.dart';

const _me = '00000000-0000-4000-8000-000000000001';
const _lina = '00000000-0000-4000-8000-000000000002';

/// A small stand-in for the server. It keeps what it is sent.
class _Server {
  final sent = <(String, String, Object?)>[];
  bool refuseLikes = false;
  final messages = <Map<String, Object?>>[];

  Future<http.Response> answer(http.Request r) async {
    http.Response json(Object? body, [int code = 200]) => http.Response(
      jsonEncode(body),
      code,
      headers: {'content-type': 'application/json; charset=utf-8'},
      request: r,
    );
    final table = r.url.pathSegments.last;
    final body = r.body.isEmpty ? null : jsonDecode(r.body);
    if (r.method != 'GET' && r.method != 'HEAD') {
      sent.add((r.method, table, body));
    }
    final one = (r.headers['Accept'] ?? r.headers['accept'] ?? '').contains(
      'object',
    );
    final now = DateTime.now().toUtc();
    if (r.method == 'POST' || r.method == 'PATCH' || r.method == 'DELETE') {
      switch (table) {
        case 'social_post_stats':
          return json([
            {'entry_id': 'p1', 'likes': 4, 'comments': 2, 'liked': false},
          ]);
        case 'direct_inbox':
          return json([]);
        case 'travel_journal_likes' when refuseLikes:
          return json({'message': 'no', 'code': '42501'}, 403);
        case 'direct_messages' when r.method == 'POST':
          messages.insert(0, {
            'id': 'm${messages.length}',
            'sender_id': _me,
            'body': (body as Map)['body'],
            'created_at': now.toIso8601String(),
          });
      }
      return json(one ? {'id': 't1', 'user_id': _me} : [], 201);
    }
    final profile = {
      'user_id': _lina,
      'username': 'lina.h',
      'display_name': 'Lina Haddad',
      'bio': '',
    };
    switch (table) {
      case 'social_profiles':
        return json(one || r.url.query.contains('eq.') ? [profile] : [profile]);
      case 'direct_threads':
        return json([
          {'id': 't1'},
        ]);
      case 'direct_messages':
        return json(messages);
      case 'travel_journal_entries':
        return json([
          {
            'id': 'p1',
            'user_id': _lina,
            'title': 'Sunrise over the dunes',
            'body': 'Sunrise over the dunes',
            'visibility': 'shared',
            'created_at':
                now.subtract(const Duration(hours: 3)).toIso8601String(),
            'updated_at': now.toIso8601String(),
          },
        ]);
      case 'portal_stories':
        return json([
          {
            'id': 's1',
            'user_id': _lina,
            'body': 'Tea with a view',
            'destination': 'Petra',
            'created_at':
                now.subtract(const Duration(hours: 1)).toIso8601String(),
          },
        ]);
    }
    return json([]);
  }
}

String _token() {
  String part(Object o) =>
      base64Url.encode(utf8.encode(jsonEncode(o))).replaceAll('=', '');
  final exp = DateTime.now().millisecondsSinceEpoch ~/ 1000 + 86400;
  return '${part({'alg': 'HS256', 'typ': 'JWT'})}.'
      '${part({'sub': _me, 'exp': exp, 'role': 'authenticated'})}.c2ln';
}

Future<void> _signIn() => Supabase.instance.client.auth.recoverSession(
  jsonEncode({
    'access_token': _token(),
    'token_type': 'bearer',
    'expires_in': 86400,
    'expires_at': DateTime.now().millisecondsSinceEpoch ~/ 1000 + 86400,
    'refresh_token': 'test',
    'user': {
      'id': _me,
      'aud': 'authenticated',
      'role': 'authenticated',
      'email': 'me@example.test',
      'app_metadata': <String, Object>{},
      'user_metadata': <String, Object>{},
      'created_at': '2026-01-01T00:00:00Z',
    },
  }),
);

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final server = _Server();

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await JordanPlaceSeed.loadBundledPlaces();
    await Supabase.initialize(
      url: 'http://localhost:54321',
      publishableKey: 'tourathi-local-test-key',
      httpClient: MockClient(server.answer),
    );
  });
  setUp(() {
    SharedPreferences.setMockInitialValues({});
    server
      ..sent.clear()
      ..messages.clear()
      ..refuseLikes = false;
  });

  Future<void> show(WidgetTester tester, Widget page) async {
    tester.view.physicalSize = const Size(430, 1600);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: MaterialApp(home: page),
      ),
    );
    await tester.pump(const Duration(milliseconds: 50));
  }

  /// Answers of the stand-in arrive in several steps.
  Future<void> settle(WidgetTester tester) async {
    for (var i = 0; i < 12; i++) {
      await tester.pump(const Duration(milliseconds: 40));
    }
  }

  group('without an account', () {
    test('browsing is open and personal pages are not', () {
      for (final open in [
        '/main',
        '/place/maan-petra',
        '/food',
        '/map',
        '/ai-planner',
        '/my-plans',
        '/near-me',
        '/jordan-pass',
        '/privacy',
        '/organized-trips',
        '/portal-community',
      ]) {
        expect(SignInGate.needsAccount(open), isFalse, reason: open);
      }
      for (final own in [
        '/profile',
        '/settings',
        '/chat/x',
        '/u/x',
        '/portal-chats',
        '/new-post',
        '/travel-wallet',
        '/home-cook',
        '/social-journal',
      ]) {
        expect(SignInGate.needsAccount(own), isTrue, reason: own);
      }
    });

    test('only pages of the app open after signing in', () {
      expect(SignInGate.safeNext('/food?tab=locals'), '/food?tab=locals');
      for (final bad in [
        null,
        '',
        'https://example.com',
        '//example.com',
        r'/\example.com',
      ]) {
        expect(SignInGate.safeNext(bad), isNull, reason: '$bad');
      }
    });

    test('what a guest saved moves to the account, once', () async {
      SharedPreferences.setMockInitialValues({
        '${GuestData.favorites}local-guest': ['maan-petra', 'aqaba-fort'],
        '${GuestData.favorites}$_me': ['maan-petra'],
        '${GuestData.plans}demo-guest': jsonEncode([
          {'id': 'new'},
        ]),
        '${GuestData.plans}$_me': jsonEncode([
          {'id': 'old'},
        ]),
      });
      await GuestData.moveTo(_me);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getStringList('${GuestData.favorites}$_me'), [
        'maan-petra',
        'aqaba-fort',
      ]);
      expect(jsonDecode(prefs.getString('${GuestData.plans}$_me')!), [
        {'id': 'new'},
        {'id': 'old'},
      ]);
      await GuestData.moveTo(_lina);
      expect(prefs.getStringList('${GuestData.favorites}$_lina'), isNull);
      await GuestData.forget(_me);
      expect(prefs.getKeys().where((k) => k.contains(_me)), isEmpty);
    });

    testWidgets('the app opens and Community explains the account', (
      tester,
    ) async {
      await show(tester, const RolePortal());
      await settle(tester);
      expect(find.byType(MainShell), findsOneWidget);
      await show(tester, const FeedScreen());
      expect(find.byKey(const Key('gate_sign_up')), findsOneWidget);
      expect(find.byKey(const Key('feed_create')), findsNothing);
    });

    testWidgets('restaurants load and an area can be chosen', (tester) async {
      // Reading a file does not finish inside the test's own clock.
      final all = (await tester.runAsync(RestaurantDirectory.load))!;
      await show(tester, const TasteJordanScreen());
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 20)),
      );
      await settle(tester);
      expect(find.text('${all.length} places'), findsOneWidget);
      await tester.tap(find.byKey(const ValueKey('area_Aqaba')));
      await tester.pump();
      final aqaba = RestaurantDirectory.search(all, area: 'Aqaba');
      expect(find.text('${aqaba.length} places'), findsOneWidget);
      expect(find.byType(RestaurantTile), findsNWidgets(25));
    });
  });

  test('phone numbers as people type them', () {
    for (final typed in [
      '0791234567',
      '079 123 4567',
      '+962 79 123 4567',
      '00962791234567',
      '962791234567',
      '+9620791234567',
      '٠٧٩١٢٣٤٥٦٧',
    ]) {
      expect(normalizePhone(typed), '+962791234567', reason: typed);
    }
    expect(normalizePhone('+44 7700 900123'), '+447700900123');
    for (final bad in ['', '12345', '0691234567', 'call me', '+96279123456']) {
      expect(normalizePhone(bad), isNull, reason: bad);
    }
  });

  group('opening hours', () {
    OpenState? at(String hours, int month, int day, int h, [int m = 0]) =>
        OpeningHours.parse(
          hours,
        )?.stateAt(DateTime.utc(2026, month, day, h, m));

    test('days, breaks and nights', () {
      // 28 December 2026 is a Monday, 1 January 2027 a Friday.
      expect(at('Mo-Su 10:00-23:00', 12, 28, 12)!.closes, 23 * 60);
      expect(at('Mo-Su 10:00-23:00', 12, 28, 9)!.opens, 600);
      expect(
        at('Sa-Th 10:00-22:00; Fr 14:00-22:00', 12, 25, 11)!.open,
        isFalse,
      );
      expect(at('Sa-Th 10:00-22:00; Fr 14:00-22:00', 12, 26, 11)!.open, isTrue);
      expect(at('Mo-Su 11:00-01:00', 12, 28, 0, 30)!.closes, 60);
      expect(at('Mo-Su 11:00-01:00', 12, 28, 2)!.open, isFalse);
      expect(at('09:00-12:00,14:00-18:00', 12, 28, 13)!.opens, 14 * 60);
      expect(at('24/7', 12, 28, 4)!.open, isTrue);
      expect(at('Mo-We 09:00-17:00; Tu off', 12, 29, 10)!.open, isFalse);
    });

    test('seasons', () {
      const petra = 'Mar-Sep 06:00-18:00; Oct-Feb 06:30-17:00';
      expect(at(petra, 7, 1, 17, 30)!.open, isTrue);
      expect(at(petra, 12, 28, 17, 30)!.open, isFalse);
      expect(at('Sa-Th 10:00-19:00; Fr off; Aug off', 8, 3, 12)!.open, isFalse);
    });

    test('anything unclear is not guessed', () {
      for (final odd in [
        null,
        '',
        'Mo-Su 09:00+',
        'open until 03.00 am everyday',
        'Mo-Su 12:00-12:00',
        'sunrise-sunset',
      ]) {
        expect(OpeningHours.parse(odd), isNull, reason: '$odd');
      }
    });

    test('every schedule written for a place can be read', () {
      var read = 0;
      for (final p in JordanPlaceSeed.places) {
        final hours = JordanPlaceSeed.curatedRecord(p.id)?['opening_hours'];
        final schedule = hours is Map ? hours['schedule'] as String? : null;
        if (schedule == null) continue;
        expect(OpeningHours.parse(schedule), isNotNull, reason: p.id);
        read++;
      }
      expect(read, greaterThan(30));
    });
  });

  test('restaurants cover every governorate', () async {
    final all = await RestaurantDirectory.load();
    expect(all.length, greaterThan(1000));
    expect({for (final r in all) r.id}.length, all.length);
    for (final (area, _) in jordanAreas) {
      expect(all.where((r) => r.area == area), isNotEmpty, reason: area);
    }
    for (final r in all) {
      expect(r.name(true).trim(), isNotEmpty);
      expect(r.name(false).trim(), isNotEmpty);
      expect(r.lat, inInclusiveRange(29.1, 33.4));
      expect(r.lon, inInclusiveRange(34.8, 39.4));
      if (r.phone != null) expect(normalizePhone(r.phone!), r.phone);
    }
    expect(all.where((r) => r.area == 'Aqaba').length, greaterThan(50));
  });

  group('Jordan Pass', () {
    JordanPassQuote quote({int petra = 1, int nights = 4, bool visa = true}) =>
        JordanPassQuote(
          sites:
              JordanPassQuote.included
                  .where((p) => p.id == 'jerash-roman-city')
                  .toList(),
          petraDays: petra,
          nights: nights,
          paysVisa: visa,
        );

    test('adds up', () {
      expect(quote().separately, 100); // 10 + 50 + 40
      expect(quote().withPass, 70);
      expect(quote().saving, 30);
      expect(quote(visa: false).saving, -10);
      expect(quote(nights: 1).withPass, 110);
      expect(quote(petra: 3).pass.name, 'Jordan Expert');
      expect(quote(petra: 0).pass.name, 'Jordan Wanderer');
    });

    test('every listed place exists and has a price', () {
      expect({
        for (final p in JordanPassQuote.included) p.id,
      }, JordanPassQuote.includedIds);
    });

    testWidgets('answers change with the choices', (tester) async {
      await show(tester, const JordanPassScreen());
      expect(find.text('The pass saves you 35 JOD'), findsOneWidget);
      await tester.tap(find.byKey(const Key('petra_less')));
      await tester.pump();
      expect(
        find.text('Paying at each gate is 15 JOD cheaper'),
        findsOneWidget,
      );
    });
  });

  testWidgets('the privacy policy ends with an address to write to', (
    tester,
  ) async {
    await show(tester, const PrivacyPolicyScreen());
    await tester.scrollUntilVisible(
      find.text('achic8000@gmail.com'),
      400,
      scrollable: find.byType(Scrollable).first,
    );
    expect(find.text('Contact us'), findsOneWidget);
  });

  testWidgets('Near me lists the closest places from a town', (tester) async {
    await show(tester, const NearMeScreen());
    await tester.tap(find.byKey(const ValueKey('town_Wadi Musa (Petra)')));
    await tester.pump();
    final near = placesNear(const LatLng(30.3216, 35.4801));
    expect(find.byKey(ValueKey('near_${near.first.$1.id}')), findsOneWidget);
    expect(near.first.$2, lessThan(near.last.$2));
  });

  test('an offline trip keeps the road and its turns', () {
    final day = OfflineTripStore.parseRoute(
      ['a', 'b'],
      {
        'routes': [
          {
            'distance': 1200.4,
            'duration': 90,
            'geometry': {
              'coordinates': [
                [35.0, 30.0],
                [35.01, 30.00001],
                [35.02, 30.0],
                [35.02, 30.02],
              ],
            },
            'legs': [
              {
                'steps': [
                  {
                    'name': 'Tourism Street',
                    'distance': 300,
                    'maneuver': {'type': 'depart', 'modifier': 'right'},
                  },
                  {
                    'name': 'x',
                    'distance': 20,
                    'maneuver': {'type': 'new name', 'modifier': 'straight'},
                  },
                  {
                    'name': '',
                    'distance': 900,
                    'maneuver': {'type': 'turn', 'modifier': 'left'},
                  },
                  {
                    'name': '',
                    'distance': 0,
                    'maneuver': {'type': 'arrive'},
                  },
                ],
              },
            ],
          },
        ],
      },
    );
    expect(day.line.length, 3, reason: 'the point on the straight is dropped');
    final back = OfflineDay.fromJson(
      jsonDecode(jsonEncode(day.toJson())) as Map<String, dynamic>,
    );
    expect(
      [for (final s in back.legs.single) s.text(false)],
      ['Start on Tourism Street', 'Turn left', 'Arrive at the stop'],
    );
    expect(back.legs.single[1].text(true), 'انعطف يسارًا');
    expect(back.metres, 1200);
  });

  test('captions keep their words and fit the title', () {
    expect(titleForCaption(''), photoOnlyTitle);
    expect(titleForCaption('Hello\nJordan'), 'Hello');
    final long = titleForCaption('ب' * 200);
    expect(long.length, lessThanOrEqualTo(80));
    expect(titleForCaption('🐪' * 90).runes.length, lessThanOrEqualTo(80));
  });

  group('signed in', () {
    setUp(_signIn);

    testWidgets('the feed shows names, stories and counts, and likes', (
      tester,
    ) async {
      await show(tester, const FeedScreen());
      await settle(tester);
      expect(find.text('Lina Haddad'), findsWidgets);
      expect(find.text('Sunrise over the dunes'), findsOneWidget);
      expect(find.text('4 likes'), findsOneWidget);
      expect(find.text('View all 2 comments'), findsOneWidget);
      await tester.tap(find.byKey(const Key('like_p1')));
      await settle(tester);
      expect(find.text('5 likes'), findsOneWidget);
      expect(
        server.sent.where((s) => s.$2 == 'travel_journal_likes').length,
        1,
      );
    });

    testWidgets('a like that was refused is taken back', (tester) async {
      server.refuseLikes = true;
      await show(tester, const FeedScreen());
      await settle(tester);
      await tester.tap(find.byKey(const Key('like_p1')));
      await settle(tester);
      expect(find.text('4 likes'), findsOneWidget);
      expect(find.byType(SnackBar), findsOneWidget);
      await tester.pump(const Duration(seconds: 6));
    });

    testWidgets('a private message is sent and shown', (tester) async {
      await show(tester, const DirectChatScreen(otherId: _lina));
      await settle(tester);
      expect(find.text('Say hello to Lina Haddad'), findsOneWidget);
      await tester.enterText(find.byType(TextField), 'Marhaba!');
      await tester.tap(find.byKey(const Key('send_message')));
      await settle(tester);
      expect(find.text('Marhaba!'), findsOneWidget);
      expect(
        server.sent
            .where((s) => s.$1 == 'POST' && s.$2 == 'direct_messages')
            .single
            .$3,
        {'thread_id': 't1', 'body': 'Marhaba!'},
      );
      // Ends the polling of the chat.
      await tester.pumpWidget(const SizedBox());
    });

    testWidgets('deleting an account needs a deliberate step', (tester) async {
      await show(tester, const Scaffold(body: DeleteAccountDialog()));
      final delete = find.byKey(const Key('delete_confirm'));
      expect(tester.widget<FilledButton>(delete).onPressed, isNull);
      await tester.tap(find.byKey(const Key('delete_understood')));
      await tester.pump();
      expect(tester.widget<FilledButton>(delete).onPressed, isNotNull);
    });
  });
}
