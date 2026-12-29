import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../language/language_screen.dart';

/// Explains a refused sign-in or sign-up in the visitor's language.
String authErrorText(AuthException error, bool ar) {
  if (error is AuthRetryableFetchException) return connectionErrorText(ar);
  final text = switch (error.code) {
    'invalid_credentials' => (
      'The email or password is not correct.',
      'البريد الإلكتروني أو كلمة المرور غير صحيحة.',
    ),
    'email_not_confirmed' => (
      'Confirm your email first. Open the link we sent you.',
      'أكّد بريدك الإلكتروني أولًا بفتح الرابط الذي أرسلناه إليك.',
    ),
    'user_already_exists' || 'email_exists' => (
      'This email already has an account. Sign in instead.',
      'لهذا البريد حساب بالفعل. سجّل الدخول بدلًا من ذلك.',
    ),
    'weak_password' => (
      'Choose a stronger password.',
      'اختر كلمة مرور أقوى.',
    ),
    'same_password' => (
      'Choose a password different from the old one.',
      'اختر كلمة مرور مختلفة عن القديمة.',
    ),
    'over_request_rate_limit' || 'over_email_send_rate_limit' => (
      'Too many attempts. Wait a few minutes and try again.',
      'محاولات كثيرة. انتظر بضع دقائق ثم حاول مجددًا.',
    ),
    'user_banned' => (
      'This account is suspended.',
      'هذا الحساب موقوف.',
    ),
    _ => (error.message, 'تعذر إتمام الطلب. حاول مجددًا.'),
  };
  return ar ? text.$2 : tr(text.$1);
}

String connectionErrorText(bool ar) =>
    ar
        ? 'تعذر الاتصال الآن. تحقق من الإنترنت وحاول مجددًا.'
        : tr('Could not connect right now. Check your internet and try again.');

bool readArabic(BuildContext context) => context.read<AppProvider>().isArabic;

/// Switches the language before signing in, when the settings are out of reach.
class AuthLanguageButton extends StatelessWidget {
  const AuthLanguageButton({super.key});

  @override
  Widget build(BuildContext context) {
    final language = context.watch<AppProvider>().language;
    return TextButton.icon(
      key: const Key('auth_language'),
      onPressed:
          () => Navigator.of(context).push(
            MaterialPageRoute<void>(builder: (_) => const LanguageScreen()),
          ),
      icon: const Icon(Icons.language_rounded, size: 19),
      label: Text(language.name),
    );
  }
}
