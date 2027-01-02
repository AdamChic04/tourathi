import 'dart:async';
import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/auth_redirects.dart';
import '../../core/supabase_config.dart';
import '../../core/words.dart';

/// "Continue with Google" and "Continue with Apple". Each button shows only
/// when that way of signing in is switched on in Supabase, so nothing has to be
/// changed in the app when it is.
class OtherSignIn extends StatefulWidget {
  const OtherSignIn({
    super.key,
    required this.onSignedIn,
    required this.onError,
    this.load,
  });
  final Future<void> Function(User user) onSignedIn;
  final void Function(Object error) onError;

  /// For tests: which ways are switched on.
  final Future<Set<String>> Function()? load;

  static Future<Set<String>> switchedOn() async {
    final answer = await http
        .get(
          Uri.parse('${SupabaseConfig.url}/auth/v1/settings'),
          headers: {'apikey': SupabaseConfig.publishableKey},
        )
        .timeout(const Duration(seconds: 10));
    final ways = (jsonDecode(answer.body) as Map)['external'] as Map;
    return {
      for (final w in const ['google', 'apple'])
        if (ways[w] == true) w,
    };
  }

  @override
  State<OtherSignIn> createState() => _OtherSignInState();
}

class _OtherSignInState extends State<OtherSignIn> {
  Set<String> _ways = const {};
  StreamSubscription<AuthState>? _waiting;

  @override
  void initState() {
    super.initState();
    _find();
  }

  @override
  void dispose() {
    _waiting?.cancel();
    super.dispose();
  }

  Future<void> _find() async {
    try {
      final ways = await (widget.load ?? OtherSignIn.switchedOn)();
      if (mounted) setState(() => _ways = ways);
    } catch (_) {
      // Email and password always work.
    }
  }

  Future<void> _go(String way) async {
    try {
      final auth = Supabase.instance.client.auth;
      await _waiting?.cancel();
      _waiting = auth.onAuthStateChange.listen((s) {
        if (s.event == AuthChangeEvent.signedIn && s.session != null) {
          _waiting?.cancel();
          if (mounted) unawaited(widget.onSignedIn(s.session!.user));
        }
      }, onError: widget.onError);
      await auth.signInWithOAuth(
        way == 'apple' ? OAuthProvider.apple : OAuthProvider.google,
        redirectTo: AuthRedirects.callback,
        authScreenLaunchMode:
            kIsWeb ? LaunchMode.platformDefault : LaunchMode.externalApplication,
      );
    } catch (e) {
      widget.onError(e);
    }
  }

  @override
  Widget build(BuildContext context) =>
      _ways.isEmpty
          ? const SizedBox.shrink()
          : Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const SizedBox(height: 14),
              for (final (way, icon, text) in [
                (
                  'apple',
                  Icons.apple,
                  context.say('Continue with Apple', 'المتابعة باستخدام Apple'),
                ),
                (
                  'google',
                  Icons.login_rounded,
                  context.say(
                    'Continue with Google',
                    'المتابعة باستخدام Google',
                  ),
                ),
              ])
                if (_ways.contains(way))
                  Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: OutlinedButton.icon(
                      key: Key('auth_$way'),
                      onPressed: () => _go(way),
                      style: OutlinedButton.styleFrom(
                        minimumSize: const Size.fromHeight(50),
                      ),
                      icon: Icon(icon),
                      label: Text(text),
                    ),
                  ),
            ],
          );
}
