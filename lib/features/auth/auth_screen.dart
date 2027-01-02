import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/auth_redirects.dart';
import '../../core/auth/guest_data.dart';
import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/phone_number.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/tourathi_brand_mark.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/theme/app_typography.dart';
import 'auth_text.dart';
import 'other_sign_in.dart';

/// One email/password authentication form; no public admin self-registration.
class AuthScreen extends StatefulWidget {
  const AuthScreen({super.key, required this.isSignUp, this.portal, this.next});
  final String? portal;

  /// The page to open afterwards, when someone was asked to sign in there.
  final String? next;
  final bool isSignUp;

  @override
  State<AuthScreen> createState() => _AuthScreenState();
}

class _AuthScreenState extends State<AuthScreen>
    with SingleTickerProviderStateMixin {
  final _formKey = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _phone = TextEditingController();
  final _email = TextEditingController();
  final _password = TextEditingController();
  final _confirm = TextEditingController();
  bool _working = false;
  bool _showPassword = false;
  late final AnimationController _intro;
  late final Animation<double> _introFade;
  late final Animation<Offset> _introSlide;

  @override
  void initState() {
    super.initState();
    _intro = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 620),
    );
    final eased = CurvedAnimation(parent: _intro, curve: Curves.easeOutCubic);
    _introFade = eased;
    _introSlide = Tween<Offset>(
      begin: const Offset(0, .035),
      end: Offset.zero,
    ).animate(eased);
    _intro.forward();
  }

  @override
  void dispose() {
    _intro.dispose();
    _name.dispose();
    _phone.dispose();
    _email.dispose();
    _password.dispose();
    _confirm.dispose();
    super.dispose();
  }

  String get _target =>
      const ['tourist', 'organizer', 'seller', 'admin'].contains(widget.portal)
          ? '/${widget.portal}'
          : SignInGate.safeNext(widget.next) ?? '/main';
  String _portalLabel(bool ar) => switch (widget.portal) {
    'tourist' => ar ? 'بوابة الزوار' : tr('Tourist portal'),
    'organizer' => ar ? 'بوابة المنظمين' : tr('Organizer portal'),
    'seller' => ar ? 'بوابة البائعين والطهاة' : tr('Sellers and home cooks'),
    'admin' => ar ? 'بوابة الإدارة' : tr('Administrator portal'),
    _ => 'TouRathi',
  };
  bool get _partnerLogin =>
      widget.portal == 'organizer' || widget.portal == 'admin';

  /// Sellers and home cooks register here by themselves.
  bool get _seller => widget.portal == 'seller';

  void _notice(String text) {
    if (!mounted) return;
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(SnackBar(content: Text(text)));
  }

  /// Offers to save the sign-in, then removes the typed email and password.
  /// Without this the web build keeps both in hidden fields on later pages.
  void _finishAutofill() {
    TextInput.finishAutofillContext();
    _password.clear();
    _confirm.clear();
  }

  Future<void> _submit() async {
    if (_working || !(_formKey.currentState?.validate() ?? false)) return;
    setState(() => _working = true);
    try {
      final auth = Supabase.instance.client.auth;
      final email = _email.text.trim();
      if (widget.isSignUp) {
        final response = await auth.signUp(
          email: email,
          password: _password.text,
          data: {
            'full_name': _name.text.trim(),
            if (_seller) 'account_type': 'seller',
            if (normalizePhone(_phone.text) case final phone?) 'phone': phone,
          },
          emailRedirectTo: AuthRedirects.callback,
        );
        _finishAutofill();
        if (!mounted) return;
        if (response.session != null) {
          await GuestData.moveTo(response.session!.user.id);
          if (mounted) context.go(_target);
        } else {
          context.go('/verify-email?email=${Uri.encodeComponent(email)}');
        }
      } else {
        final signedIn = await auth.signInWithPassword(
          email: email,
          password: _password.text,
        );
        _finishAutofill();
        if (signedIn.user case final user?) await GuestData.moveTo(user.id);
        if (mounted) context.go(_target);
      }
    } on AuthException catch (e) {
      if (mounted) _notice(authErrorText(e, readArabic(context)));
    } catch (_) {
      if (mounted) _notice(connectionErrorText(readArabic(context)));
    } finally {
      if (mounted) setState(() => _working = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final isSignUp = widget.isSignUp;
    final ar = context.watch<AppProvider>().isArabic;
    final colors = Theme.of(context).colorScheme;
    final bg = Theme.of(context).scaffoldBackgroundColor;
    final form = Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 32),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 430),
          child: Form(
            key: _formKey,
            // Groups the fields so that _finishAutofill can release them all.
            child: AutofillGroup(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const Align(
                    alignment: AlignmentDirectional.centerEnd,
                    child: AuthLanguageButton(),
                  ),
                  const _AuthBrand(),
                  const SizedBox(height: 36),
                  Text(
                    isSignUp && !_seller
                        ? (ar ? 'أنشئ حسابك' : tr('Create your account'))
                        : widget.portal == null
                        ? (ar ? 'مرحبًا بعودتك' : tr('Welcome back'))
                        : _portalLabel(ar),
                    textAlign: TextAlign.center,
                    style: const TextStyle(
                      fontFamily: AppTypography.displayFont,
                      fontFamilyFallback: AppTypography.displayFallback,
                      fontSize: 27,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    _seller
                        ? isSignUp
                            ? (ar
                                ? 'أنشئ حسابًا لتعرض طعامك وبضاعتك. لديك حساب في تراثي؟ سجّل الدخول به.'
                                : tr(
                                  'Create an account to post your food and goods. Already on TouRathi? Sign in with the same account.',
                                ))
                            : (ar
                                ? 'سجّل الدخول لعرض طعامك وبضاعتك ومتابعة طلباتك.'
                                : tr(
                                  'Sign in to post your food and goods and see your orders.',
                                ))
                        : isSignUp
                        ? (ar
                            ? 'ابدأ اكتشاف الأردن مع TouRathi.'
                            : tr('Start discovering Jordan with TouRathi.'))
                        : _partnerLogin
                        ? (ar
                            ? 'سجّل الدخول بحسابك المعتمد.'
                            : tr('Sign in with your approved account.'))
                        : (ar
                            ? 'سجّل الدخول لمواصلة استكشاف الأردن.'
                            : tr('Sign in to continue exploring Jordan.')),
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      color: colors.onSurface.withValues(alpha: .65),
                    ),
                  ),
                  const SizedBox(height: 30),
                  if (isSignUp) ...[
                    TextFormField(
                      key: const Key('auth_full_name'),
                      controller: _name,
                      textCapitalization: TextCapitalization.words,
                      textInputAction: TextInputAction.next,
                      decoration: InputDecoration(
                        labelText: ar ? 'الاسم الكامل' : tr('Full name'),
                        helperText:
                            ar
                                ? 'يظهر في ملفك الشخصي، ويمكنك تغييره.'
                                : tr(
                                  'Shown on your profile. You can change it.',
                                ),
                        prefixIcon: const Icon(Icons.person_outline_rounded),
                      ),
                      validator: (value) {
                        if ((value ?? '').trim().isEmpty)
                          return ar ? 'أدخل اسمك' : tr('Enter your name');
                        if (value!.trim().length > 120)
                          return ar
                              ? 'الاسم طويل جدًا'
                              : tr('Name is too long');
                        return null;
                      },
                    ),
                    const SizedBox(height: 14),
                    TextFormField(
                      key: const Key('auth_phone'),
                      controller: _phone,
                      keyboardType: TextInputType.phone,
                      textInputAction: TextInputAction.next,
                      textDirection: TextDirection.ltr,
                      autofillHints: const [AutofillHints.telephoneNumber],
                      decoration: InputDecoration(
                        labelText:
                            _seller
                                ? (ar ? 'رقم الهاتف' : tr('Phone number'))
                                : ar
                                ? 'رقم الهاتف (اختياري)'
                                : tr('Phone number (optional)'),
                        hintText: '0791234567',
                        helperText:
                            ar
                                ? 'رقمك خاص ولا يظهر للآخرين. أضف رمز الدولة إن كان من خارج الأردن.'
                                : tr(
                                  'Private, never shown to others. Add the country code if it is not Jordanian.',
                                ),
                        helperMaxLines: 3,
                        prefixIcon: const Icon(Icons.phone_outlined),
                      ),
                      validator:
                          (value) =>
                              (!_seller && (value ?? '').trim().isEmpty) ||
                                      normalizePhone(value!) != null
                                  ? null
                                  : (ar
                                      ? 'أدخل رقمًا صحيحًا، مثل 0791234567 أو ‎+44…'
                                      : tr(
                                        'Enter a valid number, such as 0791234567 or +44…',
                                      )),
                    ),
                    const SizedBox(height: 14),
                  ],
                  TextFormField(
                    key: const Key('auth_email'),
                    controller: _email,
                    keyboardType: TextInputType.emailAddress,
                    textInputAction: TextInputAction.next,
                    autofillHints: const [AutofillHints.email],
                    decoration: InputDecoration(
                      labelText: ar ? 'البريد الإلكتروني' : tr('Email address'),
                      prefixIcon: const Icon(Icons.mail_outline_rounded),
                    ),
                    validator: (value) {
                      final email = (value ?? '').trim();
                      if (!RegExp(
                        r'^[^\s@]+@[^\s@]+\.[^\s@]+$',
                      ).hasMatch(email)) {
                        return ar
                            ? 'أدخل بريدًا إلكترونيًا صحيحًا'
                            : tr('Enter a valid email');
                      }
                      return null;
                    },
                  ),
                  const SizedBox(height: 14),
                  TextFormField(
                    key: const Key('auth_password'),
                    controller: _password,
                    obscureText: !_showPassword,
                    textInputAction:
                        isSignUp ? TextInputAction.next : TextInputAction.done,
                    onFieldSubmitted: (_) {
                      if (!isSignUp) _submit();
                    },
                    autofillHints: [
                      isSignUp
                          ? AutofillHints.newPassword
                          : AutofillHints.password,
                    ],
                    decoration: InputDecoration(
                      labelText: ar ? 'كلمة المرور' : tr('Password'),
                      prefixIcon: const Icon(Icons.lock_outline_rounded),
                      suffixIcon: IconButton(
                        tooltip:
                            _showPassword
                                ? (ar
                                    ? 'إخفاء كلمة المرور'
                                    : tr('Hide password'))
                                : (ar
                                    ? 'إظهار كلمة المرور'
                                    : tr('Show password')),
                        onPressed:
                            () =>
                                setState(() => _showPassword = !_showPassword),
                        icon: Icon(
                          _showPassword
                              ? Icons.visibility_off_outlined
                              : Icons.visibility_outlined,
                        ),
                      ),
                    ),
                    validator:
                        (value) =>
                            (value ?? '').length < 8
                                ? (ar
                                    ? 'استخدم ٨ أحرف على الأقل'
                                    : tr('Use at least 8 characters'))
                                : null,
                  ),
                  if (isSignUp) ...[
                    const SizedBox(height: 14),
                    TextFormField(
                      key: const Key('auth_confirm_password'),
                      controller: _confirm,
                      obscureText: !_showPassword,
                      textInputAction: TextInputAction.done,
                      decoration: InputDecoration(
                        labelText:
                            ar ? 'تأكيد كلمة المرور' : tr('Confirm password'),
                        prefixIcon: const Icon(Icons.verified_user_outlined),
                      ),
                      validator:
                          (value) =>
                              value != _password.text
                                  ? (ar
                                      ? 'كلمتا المرور غير متطابقتين'
                                      : tr('Passwords do not match'))
                                  : null,
                    ),
                  ] else ...[
                    Align(
                      alignment: AlignmentDirectional.centerEnd,
                      child: TextButton(
                        onPressed:
                            _working
                                ? null
                                : () => context.push('/forgot-password'),
                        child: Text(
                          ar ? 'نسيت كلمة المرور؟' : tr('Forgot password?'),
                        ),
                      ),
                    ),
                  ],
                  const SizedBox(height: 20),
                  SizedBox(
                    height: 54,
                    child: FilledButton(
                      key: const Key('auth_submit'),
                      onPressed: _working ? null : _submit,
                      style: FilledButton.styleFrom(
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(16),
                        ),
                      ),
                      child:
                          _working
                              ? const SizedBox(
                                width: 22,
                                height: 22,
                                child: CircularProgressIndicator(
                                  strokeWidth: 2,
                                ),
                              )
                              : Text(
                                isSignUp
                                    ? (ar
                                        ? 'إنشاء الحساب'
                                        : tr('Create account'))
                                    : (ar ? 'تسجيل الدخول' : tr('Sign in')),
                                style: const TextStyle(
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                    ),
                  ),
                  if (!_partnerLogin)
                    OtherSignIn(
                      onSignedIn: (user) async {
                        await GuestData.moveTo(user.id);
                        if (context.mounted) context.go(_target);
                      },
                      onError: (_) {
                        if (mounted) {
                          _notice(connectionErrorText(readArabic(context)));
                        }
                      },
                    ),
                  const SizedBox(height: 22),
                  if (!_partnerLogin || isSignUp)
                    Wrap(
                      alignment: WrapAlignment.center,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        Text(
                          isSignUp
                              ? (ar
                                  ? 'لديك حساب؟'
                                  : tr('Already have an account?'))
                              : _seller
                              ? (ar
                                  ? 'تبيع لأول مرة؟'
                                  : tr('New seller or cook?'))
                              : (ar
                                  ? 'جديد في TouRathi؟'
                                  : tr('New to TouRathi?')),
                        ),
                        TextButton(
                          onPressed:
                              _working
                                  ? null
                                  : () => context.go(
                                    (isSignUp ? '/login' : '/signup') +
                                        (widget.portal == 'tourist' || _seller
                                            ? '?portal=${widget.portal}'
                                            : SignInGate.safeNext(
                                                  widget.next,
                                                ) !=
                                                null
                                            ? '?next=${Uri.encodeComponent(widget.next!)}'
                                            : ''),
                                  ),
                          child: Text(
                            isSignUp
                                ? (ar ? 'تسجيل الدخول' : tr('Sign in'))
                                : _seller
                                ? (ar ? 'سجّل هنا' : tr('Register here'))
                                : (ar ? 'إنشاء حساب' : tr('Sign up')),
                          ),
                        ),
                      ],
                    ),
                  if (widget.portal == null || _seller)
                    TextButton.icon(
                      key: const Key('auth_other_side'),
                      onPressed:
                          _working
                              ? null
                              : () => context.go(
                                _seller ? '/login' : '/login?portal=seller',
                              ),
                      icon: Icon(
                        _seller
                            ? Icons.explore_outlined
                            : Icons.storefront_outlined,
                        size: 19,
                      ),
                      label: Text(
                        _seller
                            ? (ar ? 'دخول الزوار' : tr('Visitor sign-in'))
                            : (ar
                                ? 'تبيع أو تطبخ؟ ادخل بوابة البائعين'
                                : tr(
                                  'Do you sell or cook? Sellers sign in here',
                                )),
                      ),
                    ),
                  if (!_partnerLogin)
                    TextButton(
                      key: const Key('auth_continue_as_guest'),
                      onPressed: _working ? null : () => context.go('/main'),
                      child: Text(
                        ar
                            ? 'المتابعة دون حساب'
                            : tr('Continue without an account'),
                      ),
                    ),
                  if (isSignUp)
                    Wrap(
                      alignment: WrapAlignment.center,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        Text(
                          ar
                              ? 'بإنشاء حساب فإنك توافق على'
                              : tr('By signing up you accept the'),
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                        TextButton(
                          onPressed: () => context.push('/privacy'),
                          child: Text(
                            ar ? 'سياسة الخصوصية' : tr('Privacy policy'),
                          ),
                        ),
                      ],
                    ),
                  const SizedBox(height: 12),
                  Text(
                    ar
                        ? 'TouRathi · اكتشف الأردن'
                        : tr('TouRathi · Discover Jordan'),
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      fontSize: 12,
                      color: colors.onSurface.withValues(alpha: .45),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
    return Scaffold(
      backgroundColor: bg,
      body: SafeArea(
        child: FadeTransition(
          opacity: _introFade,
          child: SlideTransition(
            position: _introSlide,
            child: LayoutBuilder(
              builder: (context, constraints) {
                if (constraints.maxWidth < 900) return form;
                return Row(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Expanded(child: _AuthStory(arabic: ar)),
                    Expanded(child: form),
                  ],
                );
              },
            ),
          ),
        ),
      ),
    );
  }
}

class _AuthStory extends StatelessWidget {
  const _AuthStory({required this.arabic});
  final bool arabic;

  @override
  Widget build(BuildContext context) => ExcludeSemantics(
    child: Stack(
      fit: StackFit.expand,
      children: [
        Image.asset(Heritage.petra, fit: BoxFit.cover),
        const DecoratedBox(
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [Color(0x440C211D), Color(0x330C211D), Color(0xF00C211D)],
              stops: [0, .38, 1],
            ),
          ),
        ),
        PositionedDirectional(
          start: 40,
          end: 40,
          bottom: 48,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                arabic ? 'تراث الأردن الحي' : tr('JORDAN’S LIVING HERITAGE'),
                style: Heritage.label,
              ),
              const SizedBox(height: 14),
              Text(
                arabic
                    ? 'اكتشف الأردن مع تراثي'
                    : tr('Discover Jordan with TouRathi'),
                style: Heritage.heading(arabic, 36),
              ),
            ],
          ),
        ),
      ],
    ),
  );
}

class _AuthBrand extends StatelessWidget {
  const _AuthBrand();

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        const TouRathiCompassMark(size: 92, glow: .55),
        const SizedBox(height: 15),
        const Text(
          'TouRathi',
          style: TextStyle(
            fontFamily: AppTypography.displayFont,
            fontFamilyFallback: AppTypography.displayFallback,
            fontSize: 28,
            letterSpacing: 1,
            fontWeight: FontWeight.w800,
          ),
        ),
      ],
    );
  }
}
