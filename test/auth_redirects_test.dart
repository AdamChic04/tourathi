import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'package:tourathi/core/auth/auth_redirects.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/features/auth/verify_email_screen.dart';

void main() {
  late http.Request resend;

  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    await Supabase.initialize(
      url: 'https://example.invalid',
      publishableKey: 'sb_publishable_test',
      httpClient: MockClient((request) async {
        resend = request;
        return http.Response(jsonEncode({'message_id': 'test'}), 200);
      }),
      authOptions: const FlutterAuthClientOptions(
        localStorage: EmptyLocalStorage(),
        detectSessionInUri: false,
        autoRefreshToken: false,
      ),
    );
  });

  testWidgets('resending confirmation keeps the app callback', (tester) async {
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(
          home: VerifyEmailScreen(email: 'visitor@example.test'),
        ),
      ),
    );
    await tester.pumpAndSettle();
    await tester.tap(find.text('Resend confirmation email'));
    for (var i = 0; i < 20; i++) {
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 10)),
      );
      await tester.pump(const Duration(milliseconds: 20));
    }
    expect(resend.url.path, endsWith('/auth/v1/resend'));
    expect(resend.url.queryParameters['redirect_to'], AuthRedirects.callback);
    expect(jsonDecode(resend.body)['type'], 'signup');
    expect(
      find.text('Verification email requested. Check your inbox.'),
      findsOneWidget,
    );
  });
}
