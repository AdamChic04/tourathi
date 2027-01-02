import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../i18n/translate.dart';
import '../providers/app_provider.dart';
import '../words.dart';

/// Anyone may look around. An account is asked for only at the moment it is
/// needed: to post, chat, book or buy.
class SignInGate {
  SignInGate._();

  static String? get userId {
    try {
      return Supabase.instance.client.auth.currentUser?.id;
    } catch (_) {
      return null;
    }
  }

  static bool get signedIn => userId != null;

  /// Pages that are about the person's own account.
  static bool needsAccount(String path) =>
      const {
        '/travel-updates',
        '/travel-wallet',
        '/tickets',
        '/social-journal',
        '/profile',
        '/profile/edit',
        '/settings',
        '/activity-feed',
        '/notices',
        '/people',
        '/new-post',
        '/home-cook',
        '/portal-chats',
        '/reset-password',
      }.contains(path) ||
      const [
        '/portal-chats/',
        '/group-chat/',
        '/chat/',
        '/u/',
        '/post/',
      ].any(path.startsWith);

  /// Only a page of this app may be opened after signing in.
  static String? safeNext(String? value) =>
      value != null && RegExp(r'^/(?![/\\])').hasMatch(value) ? value : null;

  static String _loginFor(BuildContext context, {bool signUp = false}) {
    String? here;
    try {
      here = GoRouterState.of(context).uri.toString();
    } catch (_) {
      // A dialog or a page outside the router.
    }
    final next = safeNext(here);
    return '${signUp ? '/signup' : '/login'}'
        '${next == null ? '' : '?next=${Uri.encodeComponent(next)}'}';
  }

  static void openLogin(BuildContext context, {bool signUp = false}) =>
      context.push(_loginFor(context, signUp: signUp));

  /// True when signed in. Otherwise explains why an account is needed.
  static Future<bool> require(
    BuildContext context, {
    required String en,
    required String ar,
  }) async {
    if (signedIn) return true;
    final signUp = await showModalBottomSheet<bool>(
      context: context,
      useSafeArea: true,
      isScrollControlled: true,
      showDragHandle: true,
      builder:
          (sheet) => Padding(
            padding: const EdgeInsets.fromLTRB(22, 0, 22, 24),
            child: SignInPrompt(
              en: en,
              ar: ar,
              onSignIn: () => Navigator.pop(sheet, false),
              onSignUp: () => Navigator.pop(sheet, true),
              onLater: () => Navigator.pop(sheet),
            ),
          ),
    );
    if (signUp != null && context.mounted) openLogin(context, signUp: signUp);
    return false;
  }
}

/// The reason for an account, with both ways in.
class SignInPrompt extends StatelessWidget {
  const SignInPrompt({
    super.key,
    required this.en,
    required this.ar,
    this.onSignIn,
    this.onSignUp,
    this.onLater,
  });
  final String en, ar;
  final VoidCallback? onSignIn, onSignUp, onLater;

  @override
  Widget build(BuildContext context) {
    final arabic = context.watch<AppProvider>().isArabic;
    final colors = Theme.of(context).colorScheme;
    return Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Icon(Icons.person_add_alt_1_rounded, size: 40, color: colors.primary),
        const SizedBox(height: 12),
        Text(
          arabic ? ar : tr(en),
          textAlign: TextAlign.center,
          style: Theme.of(context).textTheme.titleLarge,
        ),
        const SizedBox(height: 6),
        Text(
          arabic
              ? 'الحساب مجاني. ويمكنك تصفح الأماكن والخريطة والمطاعم دون حساب.'
              : tr(
                'An account is free. You can keep browsing places, the map and restaurants without one.',
              ),
          textAlign: TextAlign.center,
        ),
        const SizedBox(height: 18),
        FilledButton(
          key: const Key('gate_sign_up'),
          onPressed:
              onSignUp ?? () => SignInGate.openLogin(context, signUp: true),
          child: Text(arabic ? 'إنشاء حساب' : tr('Create an account')),
        ),
        const SizedBox(height: 8),
        OutlinedButton(
          key: const Key('gate_sign_in'),
          onPressed: onSignIn ?? () => SignInGate.openLogin(context),
          child: Text(
            arabic ? 'لدي حساب بالفعل' : tr('I already have an account'),
          ),
        ),
        if (onLater != null)
          TextButton(
            onPressed: onLater,
            child: Text(arabic ? 'ليس الآن' : tr('Not now')),
          ),
      ],
    );
  }
}

/// A whole page or tab that needs an account.
class SignInPage extends StatelessWidget {
  const SignInPage({super.key, required this.en, required this.ar});
  final String en, ar;

  @override
  Widget build(BuildContext context) => Center(
    child: SingleChildScrollView(
      padding: const EdgeInsets.all(26),
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 420),
        child: SignInPrompt(en: en, ar: ar),
      ),
    ),
  );
}

void showNotice(BuildContext context, String en, String ar) {
  ScaffoldMessenger.of(context)
    ..hideCurrentSnackBar()
    ..showSnackBar(SnackBar(content: Text(context.say(en, ar))));
}
