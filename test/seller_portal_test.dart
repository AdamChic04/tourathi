import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/auth/auth_screen.dart';
import 'package:tourathi/features/market/marketplace_screen.dart';
import 'package:tourathi/features/market/product_form.dart';
import 'package:tourathi/features/market/seller_portal.dart';
import 'package:tourathi/features/portals/role_portal.dart';
import 'package:tourathi/features/shell/main_shell.dart';

const _me = '00000000-0000-4000-8000-000000000001';
const _rana = '00000000-0000-4000-8000-000000000002';

/// A small stand-in for the server. It keeps what it is sent.
class _Server {
  final sent = <(String, String, Object?)>[];
  final rows = <String, List<Map<String, Object?>>>{};
  String role = 'seller';

  Future<http.Response> answer(http.Request r) async {
    http.Response json(Object? body, [int code = 200]) => http.Response(
      jsonEncode(body),
      code,
      headers: {'content-type': 'application/json; charset=utf-8'},
      request: r,
    );
    final table = r.url.pathSegments.last;
    if (table == 'signup') {
      sent.add((r.method, table, jsonDecode(r.body)));
      return json({'message': 'stop here'}, 400);
    }
    if (r.method != 'GET' && r.method != 'HEAD') {
      sent.add((r.method, table, r.body.isEmpty ? null : jsonDecode(r.body)));
      return json({'id': 'x', 'user_id': _me}, 201);
    }
    final found =
        table == 'account_roles'
            ? [
              {'role': role},
            ]
            : rows[table] ?? const [];
    final one = (r.headers['Accept'] ?? r.headers['accept'] ?? '').contains(
      'object',
    );
    if (!one) return json(found);
    return found.isEmpty
        ? json({'code': 'PGRST116', 'message': '0', 'details': '0 rows'}, 406)
        : json(found.first);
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

final _shop = {
  'user_id': _me,
  'shop_name': 'Rana Soap',
  'governorate': 'Ajloun',
  'about': 'Olive oil soap made at home.',
  'status': 'approved',
};
Map<String, Object?> _item(String owner) => {
  'id': 'soap',
  'organizer_id': owner,
  'title': 'Olive soap',
  'description': 'Three bars',
  'category': 'crafts',
  'price_jod': 4,
  'stock': 5,
  'published': true,
  'seller_open': true,
  'seller_name': 'Rana Soap',
  'seller_governorate': 'Ajloun',
};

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
      ..rows.clear()
      ..role = 'seller';
  });

  Future<void> settle(WidgetTester tester) async {
    for (var i = 0; i < 14; i++) {
      await tester.pump(const Duration(milliseconds: 60));
    }
  }

  /// Signing up writes to the phone's storage, outside the test's own clock.
  Future<void> send(WidgetTester tester) async {
    await tester.ensureVisible(find.byKey(const Key('auth_submit')));
    await tester.tap(find.byKey(const Key('auth_submit')));
    for (var i = 0; i < 4; i++) {
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 40)),
      );
      await settle(tester);
    }
  }

  Future<void> show(WidgetTester tester, Widget page) async {
    tester.view.physicalSize = const Size(430, 1900);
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

  testWidgets('registering in the portal asks for a phone and says seller', (
    tester,
  ) async {
    await show(tester, const AuthScreen(isSignUp: true, portal: 'seller'));
    Future<void> type(String key, String text) =>
        tester.enterText(find.byKey(Key(key)), text);
    await type('auth_full_name', 'Rana Odeh');
    await type('auth_email', 'rana@example.test');
    await type('auth_password', 'test-pass-1');
    await type('auth_confirm_password', 'test-pass-1');
    await send(tester);
    expect(server.sent, isEmpty, reason: 'a phone number is needed');
    await type('auth_phone', '0791234567');
    await send(tester);
    final data = (server.sent.single.$3! as Map)['data'] as Map;
    expect(data['account_type'], 'seller');
    expect(data['phone'], '+962791234567');
  });

  testWidgets('visitors register without becoming sellers', (tester) async {
    await show(tester, const AuthScreen(isSignUp: true));
    for (final (key, text) in [
      ('auth_full_name', 'Omar'),
      ('auth_email', 'omar@example.test'),
      ('auth_password', 'test-pass-1'),
      ('auth_confirm_password', 'test-pass-1'),
    ]) {
      await tester.enterText(find.byKey(Key(key)), text);
    }
    await send(tester);
    final data = (server.sent.single.$3! as Map)['data'] as Map;
    expect(data.containsKey('account_type'), isFalse);
  });

  testWidgets('a seller account opens the portal, and the visitor app too', (
    tester,
  ) async {
    await _signIn();
    await show(tester, const RolePortal());
    expect(find.byType(SellerPortal), findsOneWidget);
    expect(find.byKey(const Key('seller_open_shop')), findsOneWidget);
    expect(find.byKey(const Key('seller_cook')), findsOneWidget);
    expect(find.byKey(const Key('seller_add')), findsNothing);
    await show(tester, const RolePortal(requiredRole: 'tourist'));
    expect(find.byType(MainShell), findsOneWidget);
  });

  testWidgets('a visitor account may open the portal, not the admin pages', (
    tester,
  ) async {
    await _signIn();
    server.role = 'tourist';
    await show(tester, const RolePortal(requiredRole: 'seller'));
    expect(find.byType(SellerPortal), findsOneWidget);
    await show(tester, const RolePortal(requiredRole: 'admin'));
    expect(find.byIcon(Icons.lock_outline_rounded), findsOneWidget);
  });

  testWidgets('home-made food needs its allergens before it is saved', (
    tester,
  ) async {
    await _signIn();
    await show(tester, const ProductFormScreen(foodOnly: true));
    Future<void> type(String key, String text) =>
        tester.enterText(find.byKey(Key(key)), text);
    await type('product_title', 'Fig jam');
    await type('product_price', '٣,٥');
    await type('product_stock', '12');
    await tester.ensureVisible(find.byKey(const Key('product_save')));
    await tester.tap(find.byKey(const Key('product_save')));
    await settle(tester);
    expect(find.text('Buyers need this to eat safely'), findsOneWidget);
    expect(server.sent, isEmpty);
    await type('product_allergens', 'Figs, sugar, sesame');
    await tester.tap(find.byKey(const Key('product_save')));
    await settle(tester);
    final (method, table, body) = server.sent.single;
    expect((method, table), ('POST', 'marketplace_products'));
    expect(body, {
      'title': 'Fig jam',
      'description': '',
      'category': 'food',
      'allergens': 'Figs, sugar, sesame',
      'price_jod': 3.5,
      'stock': 12,
      'published': true,
    });
  });

  testWidgets('a seller sees goods and accepts an order', (tester) async {
    await _signIn();
    server.rows['shops'] = [_shop];
    server.rows['marketplace_products'] = [_item(_me)];
    server.rows['marketplace_orders'] = [
      {
        'id': 'o1',
        'buyer_id': _rana,
        'organizer_id': _me,
        'product_name': 'Olive soap',
        'unit_price_jod': 4,
        'quantity': 2,
        'status': 'pending',
        'note': 'After 5 pm',
        'created_at': '2026-12-30T10:00:00Z',
      },
    ];
    await show(tester, const SellerPortal());
    expect(find.text('New orders: 1'), findsOneWidget);
    await tester.tap(find.text('For sale'));
    await settle(tester);
    expect(
      find.textContaining('Visible to buyers · Still available: 5'),
      findsOneWidget,
    );
    await tester.tap(find.text('Orders').last);
    await settle(tester);
    expect(find.textContaining('2 × 4 JOD = 8 JOD'), findsOneWidget);
    expect(find.text('Note: After 5 pm'), findsOneWidget);
    await tester.tap(find.text('Accept'));
    await settle(tester);
    await tester.tap(find.text('Yes'));
    await settle(tester);
    expect(
      server.sent.any(
        (s) =>
            s.$1 == 'PATCH' &&
            s.$2 == 'marketplace_orders' &&
            (s.$3! as Map)['status'] == 'accepted',
      ),
      isTrue,
    );
  });

  testWidgets('a buyer finds something and orders two', (tester) async {
    await _signIn();
    server.role = 'tourist';
    server.rows['marketplace_products'] = [_item(_rana)];
    await show(tester, const MarketplaceScreen());
    await tester.tap(find.text('Olive soap'));
    await settle(tester);
    await tester.tap(find.byKey(const Key('order_more')));
    await tester.pump();
    expect(find.text('Order · 8 JOD'), findsOneWidget);
    await tester.tap(find.byKey(const Key('order_send')));
    await settle(tester);
    final order = server.sent.firstWhere((s) => s.$2 == 'marketplace_orders');
    expect(order.$3, {'product_id': 'soap', 'quantity': 2});
  });
}
