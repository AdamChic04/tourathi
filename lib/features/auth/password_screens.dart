import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/auth_redirects.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_typography.dart';
import '../../core/widgets/app_back_leading.dart';
import 'auth_text.dart';

class ForgotPasswordScreen extends StatefulWidget {
  const ForgotPasswordScreen({super.key});

  @override
  State<ForgotPasswordScreen> createState() => _ForgotPasswordScreenState();
}

class _ForgotPasswordScreenState extends State<ForgotPasswordScreen> {
  final _form = GlobalKey<FormState>();
  final _email = TextEditingController();
  bool _working = false;
  bool _sent = false;
  @override
  void dispose() { _email.dispose(); super.dispose(); }

  Future<void> _requestReset() async {
    if (!_form.currentState!.validate() || _working) return;
    setState(() => _working = true);
    try {
      await Supabase.instance.client.auth.resetPasswordForEmail(
        _email.text.trim(), redirectTo: AuthRedirects.passwordReset);
      if (mounted) setState(() => _sent = true);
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
      if (mounted) setState(() => _working = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
    appBar: AppBar(
      leading: appBackLeading(context, to: '/login'),
      title: Text(ar ? 'إعادة تعيين كلمة المرور' : tr('Reset your password')),
      actions: const [AuthLanguageButton()],
    ),
    body: Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(26),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 430),
          child: _sent
              ? Column(mainAxisSize: MainAxisSize.min, children: [
                  const Icon(Icons.mark_email_read_outlined, size: 65),
                  const SizedBox(height: 18),
                  Text(ar ? 'تفقّد بريدك' : tr('Check your email'),
                      style: const TextStyle(fontFamily: AppTypography.displayFont, fontFamilyFallback: AppTypography.displayFallback, fontSize: 25, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 12),
                  Text(ar ? 'إن كان البريد مسجلًا لدينا فسيصلك رابط لإعادة تعيين كلمة المرور.' : tr('If the address is registered, a password reset link will arrive.'), textAlign: TextAlign.center),
                  const SizedBox(height: 24),
                  FilledButton(onPressed: () => context.go('/login'),
                      child: Text(ar ? 'العودة لتسجيل الدخول' : tr('Back to sign in'))),
                ])
              : Form(
                key: _form,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Text(ar ? 'نسيت كلمة المرور؟' : tr('Forgot password?'),
                        style: const TextStyle(fontFamily: AppTypography.displayFont, fontFamilyFallback: AppTypography.displayFallback, fontSize: 27, fontWeight: FontWeight.bold)),
                    const SizedBox(height: 10),
                    Text(ar ? 'أدخل البريد الإلكتروني المرتبط بحسابك.' : tr('Enter the email address associated with your account.')),
                    const SizedBox(height: 24),
                    TextFormField(
                      controller: _email,
                      keyboardType: TextInputType.emailAddress,
                      decoration: InputDecoration(
                        labelText: ar ? 'البريد الإلكتروني' : tr('Email address'),
                        prefixIcon: const Icon(Icons.mail_outline)),
                      validator: (value) =>
                          (value ?? '').contains('@') ? null : (ar ? 'أدخل بريدًا إلكترونيًا صحيحًا' : tr('Enter a valid email')),
                    ),
                    const SizedBox(height: 22),
                    FilledButton(onPressed: _working ? null : _requestReset,
                      child: Text(_working ? (ar ? 'جارٍ الإرسال…' : tr('Sending…')) : (ar ? 'أرسل الرابط' : tr('Send reset link')))),
                  ],
                ),
              ),
        ),
      ),
    ),
  );
  }
}

class ResetPasswordScreen extends StatefulWidget {
  const ResetPasswordScreen({super.key});

  @override
  State<ResetPasswordScreen> createState() => _ResetPasswordScreenState();
}

class _ResetPasswordScreenState extends State<ResetPasswordScreen> {
  final _form = GlobalKey<FormState>();
  final _password = TextEditingController();
  final _confirm = TextEditingController();
  bool _working = false;
  @override
  void dispose() { _password.dispose(); _confirm.dispose(); super.dispose(); }

  Future<void> _updatePassword() async {
    if (!(_form.currentState?.validate() ?? false) || _working) return;
    setState(() => _working = true);
    try {
      await Supabase.instance.client.auth.updateUser(
        UserAttributes(password: _password.text));
      await Supabase.instance.client.auth.signOut();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              readArabic(context)
                  ? 'تم تحديث كلمة المرور. سجّل الدخول مجددًا.'
                  : tr('Password updated. Sign in again.'),
            ),
          ),
        );
        context.go('/login');
      }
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
      if (mounted) setState(() => _working = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
    appBar: AppBar(
      title: Text(ar ? 'كلمة مرور جديدة' : tr('Set a new password')),
      actions: const [AuthLanguageButton()],
    ),
    body: Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(26),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 430),
          child: Form(
            key: _form,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(ar ? 'أنشئ كلمة مرور جديدة' : tr('Create a new password'),
                    style: const TextStyle(fontFamily: AppTypography.displayFont, fontFamilyFallback: AppTypography.displayFallback, fontSize: 27, fontWeight: FontWeight.bold)),
                const SizedBox(height: 14),
                Text(ar ? 'استخدم ٨ أحرف على الأقل.' : tr('Use at least 8 characters.')),
                const SizedBox(height: 24),
                TextFormField(
                  controller: _password,
                  obscureText: true,
                  decoration: InputDecoration(labelText: ar ? 'كلمة المرور الجديدة' : tr('New password')),
                  validator: (v) => (v ?? '').length >= 8
                      ? null : (ar ? 'استخدم ٨ أحرف على الأقل' : tr('Use at least 8 characters')),
                ),
                const SizedBox(height: 14),
                TextFormField(
                  controller: _confirm, obscureText: true,
                  decoration: InputDecoration(labelText: ar ? 'تأكيد كلمة المرور' : tr('Confirm password')),
                  validator: (v) => v == _password.text
                      ? null : (ar ? 'كلمتا المرور غير متطابقتين' : tr('Passwords do not match')),
                ),
                const SizedBox(height: 22),
                FilledButton(
                  onPressed: _working ? null : _updatePassword,
                  child: Text(_working ? (ar ? 'جارٍ التحديث…' : tr('Updating…')) : (ar ? 'تحديث كلمة المرور' : tr('Update password'))),
                ),
              ],
            ),
          ),
        ),
      ),
    ),
  );
  }
}
