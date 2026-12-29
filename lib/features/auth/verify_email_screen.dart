import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/auth_redirects.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_typography.dart';
import 'auth_text.dart';

class VerifyEmailScreen extends StatefulWidget {
  const VerifyEmailScreen({super.key, required this.email});
  final String email;

  @override
  State<VerifyEmailScreen> createState() => _VerifyEmailScreenState();
}

class _VerifyEmailScreenState extends State<VerifyEmailScreen> {
  bool _sending = false;
  Future<void> _resend() async {
    if (widget.email.isEmpty || _sending) return;
    setState(() => _sending = true);
    try {
      await Supabase.instance.client.auth.resend(
        type: OtpType.signup,
        email: widget.email,
        emailRedirectTo: AuthRedirects.callback,
      );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            readArabic(context)
                ? 'طلبنا إرسال رسالة التأكيد. تفقّد بريدك.'
                : tr('Verification email requested. Check your inbox.'),
          ),
        ),
      );
    } on AuthException catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(authErrorText(e, readArabic(context)))),
        );
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(connectionErrorText(readArabic(context)))),
        );
      }
    } finally {
      if (mounted) setState(() => _sending = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        title: Text(ar ? 'تأكيد البريد الإلكتروني' : tr('Verify your email')),
        actions: const [AuthLanguageButton()],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 430),
          child: Padding(
            padding: const EdgeInsets.all(28),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(Icons.mark_email_unread_outlined, size: 76),
                const SizedBox(height: 22),
                Text(
                  ar ? 'تفقّد بريدك' : tr('Check your inbox'),
                  style: const TextStyle(
                    fontFamily: AppTypography.displayFont,
                    fontFamilyFallback: AppTypography.displayFallback,
                    fontSize: 26,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 12),
                Text(
                  ar
                      ? 'أرسلنا رابط تأكيد إلى \u2068${widget.email}\u2069. افتحه ثم عد إلى TouRathi وسجّل الدخول.'
                      : tr(
                        'We sent a confirmation link to {0}. Open it, then return to TouRathi and sign in.',
                        [widget.email],
                      ),
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: 25),
                FilledButton(
                  onPressed: () => context.go('/login'),
                  child: Text(ar ? 'إلى تسجيل الدخول' : tr('Go to sign in')),
                ),
                TextButton(
                  onPressed: _sending ? null : _resend,
                  child: Text(
                    _sending
                        ? (ar ? 'جارٍ الإرسال…' : tr('Sending…'))
                        : (ar
                            ? 'أعد إرسال رسالة التأكيد'
                            : tr('Resend confirmation email')),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
