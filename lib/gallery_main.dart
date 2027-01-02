import 'package:tourathi/features/food/home_food.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:provider/provider.dart';
import 'package:tourathi/features/market/seller_research.dart';
// Scratch only: the real app against an empty fake backend, for screenshots.
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'app.dart';
import 'data/mock/jordan_place_seed.dart';
import 'features/map/jordan_gis.dart';

String _b(Object o) => base64Url.encode(utf8.encode(jsonEncode(o))).replaceAll('=', '');
Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await JordanPlaceSeed.loadBundledPlaces();
  await JordanGis.load();
  final exp = DateTime.now().millisecondsSinceEpoch ~/ 1000 + 86400;
  final user = {'id': '00000000-0000-0000-0000-000000000001', 'aud': 'authenticated', 'role': 'authenticated', 'email': 'sample@example.com', 'app_metadata': {}, 'user_metadata': {'full_name': 'Sample Visitor'}, 'created_at': '2026-01-01T00:00:00Z'};
  await Supabase.initialize(
    url: 'http://localhost:8080',
    publishableKey: 'fake',
    httpClient: MockClient((r) async {
      const h = {'content-type': 'application/json; charset=utf-8'};
      if (r.url.path.contains('/auth/')) return http.Response(jsonEncode(user), 200, headers: h, request: r);
      final one = (r.headers['Accept'] ?? r.headers['accept'] ?? '').contains('object');
      if (one && r.url.path.endsWith('account_roles')) return http.Response('{"role":"tourist"}', 200, headers: h, request: r);
      final t = r.url.pathSegments.last;
      final now = DateTime.now().toUtc();
      String ago(int h) => now.subtract(Duration(hours: h)).toIso8601String();
      const ids = ['00000000-0000-0000-0000-000000000001', 'u2', 'u3', 'u4', 'u5'];
      const names = ['Sample Visitor', 'Lina (sample)', 'Omar (sample)', 'Sara (sample)', 'Um Khaled (sample)'];
      Map<String, Object?> prof(int i) => {'user_id': ids[i], 'username': ['sample.visitor', 'lina.h', 'omar_hikes', 'sara', 'um.khaled'][i], 'display_name': names[i], 'bio': i == 0 ? 'Slowly seeing all twelve governorates.' : 'Sample profile', 'avatar_path': i == 3 ? null : '${ids[i]}/x'};
      http.Response j(Object? o, [Map<String, String> x = const {}]) => http.Response(jsonEncode(o), 200, headers: {...h, ...x}, request: r);
      const pics = {'x': 'ajloun-castle', 'p1': 'maan-wadi-rum', 'p2': 'maan-petra', 'p3': 'tafilah-dana', 'p4': 'jerash-roman-city', 's': 'dead-sea', 'c': 'taste-jordan-header', 'soap': 'example-embroidery', 'jam': 'taste-jordan-header', 'weave': 'example-weaving'};
      if (r.url.path.contains('/object/sign/')) return j({'signedURL': '/assets/assets/images/places/${pics[t] ?? 'maan-petra'}.webp?x=1'});
      if (r.method == 'HEAD' || (r.headers['Prefer'] ?? r.headers['prefer'] ?? '').contains('count')) return j([], {'content-range': '*/${t == 'travel_journal_entries' ? 4 : 27}'});
      Map<String, Object?> post(int k) => {'id': 'e$k', 'user_id': ids[k % 4], 'title': 'x', 'body': ['', 'Slept under more stars than I could count. Sample post.', 'Two hours before the crowds.', 'The long way round Dana.', 'Jerash after the rain'][k], 'visibility': 'shared', 'place_id': ['', 'maan-wadi-rum', 'maan-petra', 'tafilah-dana', 'jerash-roman-city'][k], 'photo_path': 'a/p$k', 'created_at': ago(k * 5), 'updated_at': ago(1)};
      final cook = {'user_id': 'u5', 'display_name': 'Um Khaled (sample)', 'governorate': 'Aqaba', 'area': 'Old Town', 'about': 'I cook the fish dishes my mother taught me. We eat together on the roof.', 'specialties': 'Sayadieh, fried fish, tahini salad', 'languages': 'Arabic, some English', 'public_phone': null, 'photo_path': 'a/c', 'status': 'approved'};
      switch (t) {
        case 'social_profiles':
          final q = Uri.decodeComponent(r.url.query);
          final hit = [for (var i = 0; i < 5; i++) if (!q.contains('user_id=') || q.contains(ids[i])) prof(i)];
          return j(one ? hit.first : hit);
        case 'travel_journal_entries':
          return j([for (var k = 1; k < 5; k++) if (!r.url.query.contains('user_id=eq') || true) post(k)]);
        case 'social_post_stats':
          return j([for (var k = 1; k < 5; k++) {'entry_id': 'e$k', 'likes': k * 9, 'comments': k, 'liked': k == 1}]);
        case 'portal_stories':
          return j([for (var k = 1; k < 4; k++) {'id': 's$k', 'user_id': ids[k], 'body': k == 2 ? 'Tea on the way up' : '', 'destination': 'Dead Sea', 'photo_path': 'a/s', 'created_at': ago(k)}]);
        case 'direct_inbox':
          return j([for (var k = 1; k < 5; k++) {'thread_id': 't$k', 'other_id': ids[k], 'last_body': ['', 'See you at the gate at six', 'Which trail did you take?', '', 'Friday works. How many are you?'][k], 'last_photo': k == 3, 'last_post': false, 'last_sender': ids[k == 2 ? 0 : k], 'last_at': ago(k * 3), 'unread': k == 1 ? 2 : 0}]);
        case 'direct_threads':
          return j(one ? {'id': 't1'} : [{'id': 't1'}]);
        case 'direct_messages':
          return j([for (final (i, m) in const [(1, 'See you at the gate at six'), (1, 'I will bring coffee'), (0, 'Perfect. Should I bring water?'), (1, 'Are you still coming to Petra tomorrow?')].indexed) {'id': 'm$i', 'thread_id': 't1', 'sender_id': ids[m.$1], 'body': m.$2, 'created_at': ago(i + 1), 'read_at': ago(0)}]);
        case 'home_cooks':
          return j(one ? (r.url.query.contains('u5') ? cook : null) : [cook]);
        case 'notices':
          return j([for (final (i, k) in const ['message', 'order_fulfilled', 'order_new', 'review_new', 'shop_approved'].indexed) {'id': 'n$i', 'kind': k, 'ref': 'x', 'detail': ['Lina (sample)', 'Fig jam (sample)', '2 × Olive oil soap (sample)', '5 ★ Olive oil soap (sample)', 'Sample Soap House'][i], 'created_at': ago(i * 4), 'read_at': i > 2 ? ago(1) : null}]);
        case 'product_reviews':
          return j([for (var i = 0; i < 3; i++) {'id': 'r$i', 'order_id': 'zz', 'product_id': 'g0', 'author_name': ['Lina', 'Omar', 'Sara'][i], 'rating': 5 - i % 2, 'comment': i == 1 ? '' : 'Smells wonderful. Sample review.', 'created_at': ago(i * 30)}]);
        case 'market_saves':
          return j([{'product_id': 'g1', 'seller_id': null}]);
        case 'discount_codes':
          return j([{'id': 'd1', 'code': 'WELCOME10', 'percent': 10, 'ends_on': '2027-02-01', 'max_uses': 50, 'active': true}, {'id': 'd2', 'code': 'EID20', 'percent': 20, 'ends_on': null, 'max_uses': null, 'active': false}]);
        case 'home_food':
          return j([for (final (i, a) in const ['Amman', 'Irbid', 'Aqaba', 'Zarqa'].indexed) {'number': i + 1, 'name': 'Sample Kitchen ${i + 1}', 'name_ar': 'مطبخ تجريبي ${i + 1}', 'governorate': a, 'about': 'Home-cooked orders with one day of notice. Sample text.', 'about_ar': 'طلبات بيتية بإشعار قبل يوم. نص تجريبي.', 'last_post': i == 1 ? null : '2026-10-04', 'sources': ['https://www.example.com/a'], 'published': i != 2}]);
        case 'vendor_leads':
          return j([for (var i = 1; i < 8; i++) {'id': 'l$i', 'kind': i < 5 ? 'food' : 'shop', 'number': i, 'name': i == 2 ? 'مطبخ تجريبي' : 'Sample kitchen $i', 'status': i == 2 ? 'Home stated' : 'Hold', 'governorate': 'Irbid', 'site': '', 'summary': 'Advertises home-style trays and pastries to order. Sample text.', 'to_check': 'Operator identity, licence, kitchen location and current menu.', 'last_post': '28 Nov 2026', 'area_ar': 'إربد · الحي الشرقي', 'note_ar': 'يعلن عن أطباق بيتية.', 'sources': ['https://www.example.com/a', 'https://example.org/b'], 'shown': i == 6, 'contact': i == 3 ? 'contacted' : 'new', 'admin_note': ''}]);
        case 'shops':
          final shop = {'user_id': r.url.query.contains('u2') ? 'u2' : ids[0], 'shop_name': 'Sample Soap House', 'governorate': 'Ajloun', 'area': 'Orjan', 'about': 'Olive oil soap and dried herbs from our own trees. A sample shop.', 'handover': 'Pick-up in Orjan, or delivery in Amman for 3 JOD', 'public_phone': '+962790000000', 'photo_path': 'a/soap', 'status': 'approved'};
          return j(one ? shop : [shop]);
        case 'marketplace_products':
          final own = r.url.query.contains('organizer_id=eq');
          return j([for (final (i, p) in const [('Olive oil soap (sample)', 'crafts', 4, 'soap'), ('Fig jam (sample)', 'food', 3.5, 'jam'), ('Woven basket (sample)', 'crafts', 18, 'weave')].indexed) {'id': 'g$i', 'organizer_id': own ? ids[0] : 'u2', 'title': p.$1, 'description': 'Made at home in small batches. Ready two days after you order.', 'category': p.$2, 'price_jod': p.$3, 'stock': i == 2 ? 0 : 9 - i, 'published': true, 'seller_open': true, 'rating': i == 2 ? 0 : 4.6, 'rating_count': i == 2 ? 0 : 7 + i, 'allergens': i == 1 ? 'Figs, sugar, sesame' : '', 'photo_path': 'a/${p.$4}', 'seller_name': 'Sample Soap House', 'seller_governorate': 'Ajloun', 'created_at': ago(i)}]);
        case 'marketplace_orders':
          return j([for (final (i, s) in const ['pending', 'accepted', 'fulfilled'].indexed) {'id': 'o$i', 'buyer_id': 'u3', 'organizer_id': 'u2', 'product_name': 'Olive oil soap (sample)', 'unit_price_jod': 4, 'quantity': i + 1, 'status': s, 'note': i == 0 ? 'Can I pick it up on Friday?' : '', 'created_at': ago(i * 20)}]);
        case 'food_meal_bookings' when r.url.query.contains('organizer_id'):
          return j([{'id': 'b1'}]);
        case 'travel_journal_likes':
          return j([for (var k = 1; k < 4; k++) {'entry_id': 'e1', 'user_id': ids[k], 'created_at': ago(k)}]);
        case 'travel_journal_comments':
          return j([for (var k = 1; k < 4; k++) {'id': 'c$k', 'entry_id': 'e1', 'user_id': ids[k], 'body': 'Sample comment', 'created_at': ago(k * 2)}]);
        case 'social_follows':
          return j([for (var k = 1; k < 4; k++) {'follower_id': ids[k], 'following_id': ids[0], 'created_at': ago(k * 4)}]);
      }
      if (one) return http.Response('{"code":"PGRST116","message":"0 rows","details":"0 rows"}', 406, headers: h, request: r);
      return http.Response('[]', 200, headers: h, request: r);
    }),
  );
  if (!Uri.base.queryParameters.containsKey('out')) {
    final jwt = '${_b({'alg': 'HS256', 'typ': 'JWT'})}.${_b({'sub': user['id'], 'exp': exp, 'role': 'authenticated'})}.c2ln';
    await Supabase.instance.client.auth.recoverSession(jsonEncode({'access_token': jwt, 'token_type': 'bearer', 'expires_in': 86400, 'expires_at': exp, 'refresh_token': 'fake', 'user': user}));
  }
  if (Uri.base.queryParameters.containsKey('kitchens')) {
    final app = AppProvider();
    runApp(ChangeNotifierProvider.value(value: app, child: MaterialApp(theme: ThemeData(colorSchemeSeed: const Color(0xFF8A4B2A)), home: const HomeFoodScreen())));
    return;
  }
  if (Uri.base.queryParameters.containsKey('research')) {
    runApp(ChangeNotifierProvider(create: (_) => AppProvider(), child: MaterialApp(theme: ThemeData(colorSchemeSeed: const Color(0xFF8A4B2A)), home: const SellerResearchScreen())));
    return;
  }
  runApp(const TouRathiApp());
}
