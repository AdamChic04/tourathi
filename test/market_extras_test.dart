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
import 'package:tourathi/features/auth/other_sign_in.dart';
import 'package:tourathi/features/market/discount_codes.dart';
import 'package:tourathi/features/market/marketplace_screen.dart';
import 'package:tourathi/features/market/seller_numbers.dart';
import 'package:tourathi/features/notices/notices.dart';

const _me = '00000000-0000-4000-8000-000000000001';
const _rana = '00000000-0000-4000-8000-000000000002';

final _sent = <(String, String, Object?)>[];
final _rows = <String, List<Map<String, Object?>>>{};
int? _discount;

String _token() {
  String part(Object o) =>
      base64Url.encode(utf8.encode(jsonEncode(o))).replaceAll('=', '');
  final exp = DateTime.now().millisecondsSinceEpoch ~/ 1000 + 86400;
  return '${part({'alg': 'HS256', 'typ': 'JWT'})}.'
      '${part({'sub': _me, 'exp': exp, 'role': 'authenticated'})}.c2ln';
}

Map<String, Object?> _order(
  String id,
  String status, {
  num price = 4,
  int count = 1,
  String at = '2026-12-30T10:00:00Z',
  String name = 'Olive soap',
}) => {
  'id': id,
  'buyer_id': _me,
  'organizer_id': _rana,
  'product_name': name,
  'unit_price_jod': price,
  'quantity': count,
  'status': status,
  'note': '',
  'created_at': at,
};

Map<String, Object?> _notice(String id, String kind, {bool read = false}) => {
  'id': id,
  'user_id': _me,
  'kind': kind,
  'ref': 'x',
  'detail': 'Olive soap',
  'created_at': '2027-01-02T10:00:00Z',
  'read_at': read ? '2027-01-02T11:00:00Z' : null,
};

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    await Supabase.initialize(
      url: 'http://localhost:54321',
      publishableKey: 'tourathi-local-test-key',
      httpClient: MockClient((r) async {
        final table = r.url.pathSegments.last;
        http.Response json(Object? body) => http.Response(
          jsonEncode(body),
          200,
          headers: {'content-type': 'application/json; charset=utf-8'},
          request: r,
        );
        if (table == 'check_discount') return json(_discount);
        if (r.method != 'GET') {
          _sent.add((
            r.method,
            table,
            r.body.isEmpty ? r.url.query : jsonDecode(r.body),
          ));
          return json({'id': 'x'});
        }
        final found = _rows[table] ?? const [];
        final one = (r.headers['Accept'] ?? r.headers['accept'] ?? '').contains(
          'object',
        );
        if (one) return json(found.firstOrNull);
        return json([
          for (final row in found)
            if (!r.url.query.contains('read_at=is.null') ||
                row['read_at'] == null)
              row,
        ]);
      }),
    );
    await Supabase.instance.client.auth.recoverSession(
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
  });
  setUp(() {
    _sent.clear();
    _rows.clear();
    _discount = null;
    _rows['marketplace_products'] = [
      {
        'id': 'soap',
        'organizer_id': _rana,
        'title': 'Olive soap',
        'description': 'Three bars',
        'category': 'crafts',
        'price_jod': 4,
        'stock': 5,
        'published': true,
        'seller_open': true,
        'seller_name': 'Rana Soap',
        'seller_governorate': 'Ajloun',
        'rating': 4.5,
        'rating_count': 2,
      },
    ];
  });

  Future<void> settle(WidgetTester tester) async {
    for (var i = 0; i < 14; i++) {
      await tester.pump(const Duration(milliseconds: 60));
    }
  }

  Future<void> show(WidgetTester tester, Widget page) async {
    tester.view.physicalSize = const Size(430, 2200);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: MaterialApp(home: page),
      ),
    );
    await settle(tester);
  }

  testWidgets('a buyer sees stars and saves a product', (tester) async {
    await show(tester, const MarketplaceScreen());
    expect(find.text('★ 4.5 (2)'), findsOneWidget);
    expect(find.byKey(const Key('market_saved')), findsNothing);
    await tester.tap(find.byKey(const Key('save_soap')));
    await settle(tester);
    expect(_sent.single.$1, 'POST');
    expect(_sent.single.$3, {'product_id': 'soap'});
    expect(find.byKey(const Key('market_saved')), findsOneWidget);
    await tester.tap(find.byKey(const Key('save_soap')));
    await settle(tester);
    expect(_sent.last.$1, 'DELETE');
    expect(find.byKey(const Key('market_saved')), findsNothing);
  });

  testWidgets('only a delivered order can be rated, once', (tester) async {
    _rows['marketplace_orders'] = [
      _order('a', 'pending'),
      _order('b', 'fulfilled'),
      _order('c', 'fulfilled'),
    ];
    _rows['product_reviews'] = [
      {'order_id': 'c'},
    ];
    await show(tester, const MarketplaceScreen(initialTab: 2));
    expect(find.byKey(const Key('rate_a')), findsNothing);
    expect(find.byKey(const Key('rate_c')), findsNothing);
    await tester.tap(find.byKey(const Key('rate_b')));
    await settle(tester);
    await tester.tap(find.byKey(const Key('rating_send')));
    await settle(tester);
    expect(_sent, isEmpty, reason: 'stars come first');
    await tester.tap(find.byKey(const Key('star_4')));
    await settle(tester);
    await tester.tap(find.byKey(const Key('rating_send')));
    await settle(tester);
    expect(_sent.single.$3, {'order_id': 'b', 'rating': 4});
  });

  testWidgets('a discount code lowers the price before ordering', (
    tester,
  ) async {
    await show(
      tester,
      ProductScreen(product: _rows['marketplace_products']!.single),
    );
    expect(find.text('Order · 4 JOD'), findsOneWidget);
    await tester.enterText(find.byKey(const Key('order_code')), 'WRONG');
    await tester.tap(find.byKey(const Key('order_try_code')));
    await settle(tester);
    expect(find.text('This discount code does not work.'), findsOneWidget);
    _discount = 25;
    await tester.enterText(find.byKey(const Key('order_code')), 'JORDAN25');
    await tester.tap(find.byKey(const Key('order_try_code')));
    await settle(tester);
    expect(find.text('Order · 3 JOD'), findsOneWidget);
    await tester.ensureVisible(find.byKey(const Key('order_send')));
    await tester.tap(find.byKey(const Key('order_send')));
    await settle(tester);
    expect(_sent.single.$3, {
      'product_id': 'soap',
      'quantity': 1,
      'discount_code': 'JORDAN25',
    });
  });

  testWidgets('a seller makes a code, with Arabic digits too', (tester) async {
    await show(tester, const DiscountCodesScreen());
    await tester.enterText(find.byKey(const Key('code_text')), 'eid20');
    await tester.enterText(find.byKey(const Key('code_percent')), '٩٥');
    await tester.tap(find.byKey(const Key('code_add')));
    await settle(tester);
    expect(find.text('Between 5 and 90'), findsOneWidget);
    await tester.enterText(find.byKey(const Key('code_percent')), '٢٠');
    await tester.tap(find.byKey(const Key('code_add')));
    await settle(tester);
    expect(_sent.single.$3, {'code': 'EID20', 'percent': 20});
  });

  test('numbers count delivered orders, by month', () {
    final n = SellerNumbers([
      _order('a', 'fulfilled', count: 2, at: '2027-01-02T10:00:00Z'),
      _order('b', 'fulfilled', price: 10, at: '2026-12-15T10:00:00Z'),
      _order('c', 'fulfilled', name: 'Jam', at: '2026-01-15T10:00:00Z'),
      _order('d', 'accepted'),
      _order('e', 'pending'),
      _order('f', 'cancelled'),
    ], now: DateTime(2027, 1, 20));
    expect((n.delivered, n.toDeliver, n.waiting, n.total), (3, 1, 1, 22));
    expect(n.months.map((m) => m.$2), [0, 0, 0, 0, 10, 8]);
    expect(n.months.first.$1, DateTime(2026, 8));
    expect(n.best, [('Olive soap', 3), ('Jam', 1)]);
  });

  testWidgets('the bell counts, tells what is new, and the list clears it', (
    tester,
  ) async {
    _rows['notices'] = [_notice('1', 'order_accepted')];
    await show(
      tester,
      Scaffold(appBar: AppBar(actions: const [NoticeBell()])),
    );
    expect(find.text('1'), findsOneWidget);
    expect(find.byType(SnackBar), findsNothing);
    _rows['notices']!.insert(0, _notice('2', 'message'));
    await tester.pump(const Duration(seconds: 31));
    await settle(tester);
    expect(find.text('2'), findsOneWidget);
    expect(find.textContaining('You have a new message'), findsOneWidget);

    _rows['notices']!.add(_notice('3', 'shop_approved', read: true));
    await show(tester, const NoticesScreen());
    expect(find.text('The seller accepted your order'), findsOneWidget);
    await tester.tap(find.byKey(const Key('notices_read')));
    await settle(tester);
    expect(_sent.single.$2, 'notices');
    await show(tester, const SizedBox());
  });

  testWidgets('every notice of the database has its own words', (tester) async {
    final sql =
        File(
          'supabase/migrations/20270102230000_ratings_codes_notices.sql',
        ).readAsStringSync();
    expect(sql, contains("'order_'||new.status"));
    late BuildContext context;
    await show(
      tester,
      Builder(
        builder: (c) {
          context = c;
          return const SizedBox();
        },
      ),
    );
    final titles = <String>{};
    for (final kind in const [
      'order_new order_accepted order_rejected order_cancelled order_fulfilled',
      'meal_new meal_confirmed meal_declined meal_cancelled',
      'trip_new trip_confirmed trip_rejected trip_cancelled',
      'review_new message shop_approved cook_approved shop_rejected',
    ].expand((k) => k.split(' '))) {
      final n = Notice.fromJson(_notice('n', kind));
      titles.add(n.title(context));
      expect(n.title(context), isNot('Something new for you'), reason: kind);
      expect(n.route, startsWith('/'));
    }
    expect(titles.length, 18);
  });

  testWidgets('Google and Apple show only when switched on', (tester) async {
    Widget page(Set<String> ways) => Scaffold(
      body: OtherSignIn(
        key: ValueKey(ways.length),
        onSignedIn: (_) async {},
        onError: (_) {},
        load: () async => ways,
      ),
    );
    await show(tester, page({}));
    expect(find.byType(OutlinedButton), findsNothing);
    await show(tester, page({'google'}));
    expect(find.text('Continue with Google'), findsOneWidget);
    expect(find.text('Continue with Apple'), findsNothing);
  });

  test('the privacy page on the web says what the app says', () {
    String clean(String s) => s
        .replaceAll('&#x27;', "'")
        .replaceAll('&quot;', '"')
        .replaceAll('&amp;', '&');
    final page = clean(File('site/privacy.html').readAsStringSync());
    final code =
        File(
          'lib/features/account/privacy_policy_screen.dart',
        ).readAsStringSync();
    final texts = RegExp(
      r"^      '((?:[^'\\]|\\.)*)',$",
      multiLine: true,
    ).allMatches(code.split('\n  ];').first);
    expect(texts.length, greaterThan(30));
    for (final t in texts) {
      expect(page, contains(t[1]!.replaceAll(r"\'", "'")));
    }
  });
}
