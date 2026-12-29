import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/role_access.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../shell/main_shell.dart';
import '../../core/widgets/heritage_design.dart';
import 'organizer_portal.dart';
import 'admin_portal.dart';

class RolePortal extends StatefulWidget {
  const RolePortal({super.key, this.requiredRole});
  final String? requiredRole;

  @override
  State<RolePortal> createState() => _RolePortalState();
}

class _RolePortalState extends State<RolePortal> with WidgetsBindingObserver {
  late Future<String> _role;

  /// The visitor side is open without the server having confirmed the account.
  bool _offline = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _role = _load();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed && _offline) _recheck();
  }

  Future<String> _load() async {
    final client = Supabase.instance.client;
    final user = client.auth.currentUser;
    if (user == null) {
      // The visitor side is open to everyone.
      if ((widget.requiredRole ?? 'tourist') == 'tourist') return 'tourist';
      throw StateError('Sign in required');
    }
    final answer = await RoleAccess.resolve(
      userId: user.id,
      fetch: () async {
        final row =
            await client
                .from('account_roles')
                .select('role')
                .eq('user_id', user.id)
                .single();
        return row['role'] as String;
      },
    );
    _offline = answer.offline;
    if (answer.offline) _sayOffline();
    return answer.role;
  }

  /// Confirms the account in the background and leaves the screen alone when
  /// there is still no connection.
  Future<void> _recheck() async {
    try {
      final role = await _load();
      if (mounted && !_offline) {
        setState(() => _role = Future.value(role));
        ScaffoldMessenger.maybeOf(context)?.hideCurrentSnackBar();
      }
    } catch (error) {
      if (mounted && !RoleAccess.isConnectionProblem(error)) {
        setState(() => _role = Future<String>.error(error)..ignore());
      }
    }
  }

  void _openOffline() {
    _offline = true;
    _sayOffline();
    setState(() => _role = Future.value('tourist'));
  }

  void _sayOffline() => WidgetsBinding.instance.addPostFrameCallback((_) {
    if (!mounted) return;
    final ar = context.read<AppProvider>().isArabic;
    ScaffoldMessenger.maybeOf(context)
      ?..hideCurrentSnackBar()
      ..showSnackBar(
        SnackBar(
          persist: false,
          duration: const Duration(seconds: 6),
          content: Text(
            ar
                ? 'لا يوجد اتصال. الأماكن وخططك المحفوظة وأرقام الطوارئ متاحة، أما الحجوزات والمجتمع فتحتاج إلى الإنترنت.'
                : tr('No connection. Places, saved plans and emergency numbers still work. Bookings and community need the internet.'),
          ),
          action: SnackBarAction(
            label: ar ? 'إعادة المحاولة' : tr('Try again'),
            onPressed: () {
              if (mounted) _recheck();
            },
          ),
        ),
      );
  });

  Future<void> _signOut() async {
    final id = Supabase.instance.client.auth.currentUser?.id;
    if (id != null) await RoleAccess.forget(id);
    await Supabase.instance.client.auth.signOut();
    if (mounted) context.go(widget.requiredRole == null ? '/login' : '/login?portal=${widget.requiredRole}');
  }

  @override
  Widget build(BuildContext context) {
    final isArabic = context.watch<AppProvider>().isArabic;
    return FutureBuilder<String>(
      future: _role,
      builder: (context, snapshot) {
        final Widget page;
        // A recheck keeps the open screen; only a first load or a retry waits.
        final waiting = snapshot.connectionState == ConnectionState.waiting;
        if (waiting && !snapshot.hasData) {
          page = _RoleLoading(
            key: const ValueKey('role-loading'),
            isArabic: isArabic,
          );
        } else if (snapshot.hasError) {
          page = _AccessRecovery(
            key: const ValueKey('role-recovery'),
            isArabic: isArabic,
            onRetry:
                () => setState(() {
                  _role = _load();
                }),
            onSignOut: _signOut,
            // Partner pages need the server, but anyone may browse Jordan.
            onOpenOffline:
                (widget.requiredRole == null ||
                            widget.requiredRole == 'tourist') &&
                        RoleAccess.isConnectionProblem(snapshot.error!)
                    ? _openOffline
                    : null,
          );
        } else if (widget.requiredRole != null && snapshot.data != widget.requiredRole) {
          final portalName = switch (widget.requiredRole) {
            'tourist' => isArabic ? 'بوابة السائح' : tr('Tourist portal'),
            'organizer' => isArabic ? 'بوابة المنظم' : tr('Organizer portal'),
            _ => isArabic ? 'بوابة الإدارة' : tr('Administrator portal'),
          };
          page = Scaffold(
            key: const ValueKey('portal-access-denied'),
            body: SafeArea(child: Center(child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 460),
              child: Padding(padding: const EdgeInsets.all(24), child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.lock_outline_rounded, size: 58),
                  const SizedBox(height: 20),
                  Text(portalName, style: Theme.of(context).textTheme.headlineSmall, textAlign: TextAlign.center),
                  const SizedBox(height: 10),
                  Text(isArabic ? 'هذا الحساب غير مخول للدخول إلى هذه البوابة.' : tr('This account is not authorized to access this portal.'), textAlign: TextAlign.center),
                  const SizedBox(height: 20),
                  FilledButton(onPressed: _signOut, child: Text(isArabic ? 'تسجيل الدخول بحساب آخر' : tr('Sign in with another account'))),
                  TextButton(onPressed: () => context.go('/main'), child: Text(isArabic ? 'فتح بوابة حسابي' : tr('Open my account portal'))),
                ],
              )),
            ))),
          );
        } else if (snapshot.data == 'tourist') {
          page = const MainShell(key: ValueKey('tourist-home'));
        } else if (snapshot.data == 'organizer') {
          page = const OrganizerPortal(key: ValueKey('organizer-home'));
        } else if (snapshot.data == 'admin') {
          page = const AdminPortal(key: ValueKey('admin-home'));
        } else {
          page = SellerNotice(
            key: const ValueKey('seller-notice'),
            isArabic: isArabic,
            onSignOut: _signOut,
          );
        }

        return AnimatedSwitcher(
          duration: const Duration(milliseconds: 300),
          switchInCurve: Curves.easeOutCubic,
          switchOutCurve: Curves.easeInCubic,
          transitionBuilder:
              (child, animation) => FadeTransition(
                opacity: animation,
                child: SlideTransition(
                  position: Tween<Offset>(
                    begin: const Offset(0, .025),
                    end: Offset.zero,
                  ).animate(animation),
                  child: child,
                ),
              ),
          child: page,
        );
      },
    );
  }
}

class _RoleLoading extends StatelessWidget {
  const _RoleLoading({super.key, required this.isArabic});
  final bool isArabic;

  @override
  Widget build(BuildContext context) => Scaffold(
    body: DecoratedBox(
      decoration: const BoxDecoration(gradient: AppColors.nightGradient),
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const SizedBox(
              width: 26,
              height: 26,
              child: CircularProgressIndicator(
                strokeWidth: 2.5,
                color: AppColors.desertGold,
              ),
            ),
            const SizedBox(height: 18),
            Text(
              isArabic ? 'جارٍ تجهيز رحلتك' : tr('Preparing your TouRathi'),
              style: const TextStyle(
                color: AppColors.ivoryWhite,
                fontSize: 14,
                fontWeight: FontWeight.w600,
              ),
            ),
          ],
        ),
      ),
    ),
  );
}

class _AccessRecovery extends StatelessWidget {
  const _AccessRecovery({
    super.key,
    required this.isArabic,
    required this.onRetry,
    required this.onSignOut,
    this.onOpenOffline,
  });
  final bool isArabic;
  final VoidCallback onRetry;
  final VoidCallback? onOpenOffline;
  final VoidCallback onSignOut;

  @override
  Widget build(BuildContext context) {
    final ink = Theme.of(context).colorScheme.onSurface;
    return Scaffold(
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 430),
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Card(
              child: Padding(
                padding: const EdgeInsets.all(26),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Container(
                      width: 58,
                      height: 58,
                      decoration: BoxDecoration(
                        color: AppColors.terracotta.withValues(alpha: .1),
                        borderRadius: BorderRadius.circular(19),
                      ),
                      child: const Icon(
                        Icons.shield_outlined,
                        color: AppColors.terracotta,
                        size: 28,
                      ),
                    ),
                    const SizedBox(height: 18),
                    Text(
                      isArabic
                          ? 'تعذّر التحقق من الحساب'
                          : tr('We couldn’t verify access'),
                      textAlign: TextAlign.center,
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                    const SizedBox(height: 8),
                    Text(
                      isArabic
                          ? 'تحقق من اتصالك وحاول مرة أخرى.'
                          : tr('Check your connection and try again. Your account is still safe.'),
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        color: ink.withValues(alpha: .82),
                        height: 1.45,
                      ),
                    ),
                    const SizedBox(height: 22),
                    SizedBox(
                      width: double.infinity,
                      child: FilledButton.icon(
                        onPressed: onRetry,
                        icon: const Icon(Icons.refresh_rounded),
                        label: Text(isArabic ? 'إعادة المحاولة' : tr('Try again')),
                      ),
                    ),
                    if (onOpenOffline != null) ...[
                      const SizedBox(height: 8),
                      SizedBox(
                        width: double.infinity,
                        child: OutlinedButton.icon(
                          onPressed: onOpenOffline,
                          icon: const Icon(Icons.cloud_off_outlined),
                          label: Text(
                            isArabic
                                ? 'تصفح دون اتصال'
                                : tr('Browse without internet'),
                          ),
                        ),
                      ),
                    ],
                    TextButton(
                      onPressed: onSignOut,
                      child: Text(isArabic ? 'تسجيل الخروج' : tr('Sign out')),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Sellers can sign in, but their tools do not exist yet. The page says so
/// and points to what does work.
class SellerNotice extends StatelessWidget {
  const SellerNotice({
    super.key,
    required this.isArabic,
    required this.onSignOut,
  });
  final bool isArabic;
  final VoidCallback onSignOut;

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: Text(isArabic ? 'حساب البائع' : tr('Seller account')),
      actions: [
        IconButton(
          tooltip: isArabic ? 'إعدادات الحساب' : tr('Account settings'),
          onPressed: () => context.push('/settings'),
          icon: const Icon(Icons.settings_outlined),
        ),
        const SizedBox(width: 8),
      ],
    ),
    body: Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(28),
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 430),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Icon(
                Icons.construction_rounded,
                size: 56,
                color: HeritageTone.of(context).accent,
              ),
              const SizedBox(height: 18),
              Text(
                isArabic
                    ? 'أدوات البائع غير متاحة بعد'
                    : tr('Seller tools are not available yet'),
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 12),
              Text(
                isArabic
                    ? 'لا يمكنك إضافة المنتجات أو إدارة الطلبات من هذا الحساب حاليًا. تُباع المنتجات في السوق عبر حسابات المنظمين، فاطلب من إدارة التطبيق حساب منظم إن أردت البيع الآن.'
                    : tr('You cannot add products or manage orders from this account for now. Marketplace products are sold through organizer accounts, so ask the app’s administrator for one if you want to sell today.'),
                textAlign: TextAlign.center,
                style: const TextStyle(height: 1.5),
              ),
              const SizedBox(height: 26),
              FilledButton.icon(
                onPressed: () => context.push('/marketplace'),
                icon: const Icon(Icons.storefront_outlined),
                label: Text(isArabic ? 'تصفح السوق' : tr('Browse the marketplace')),
              ),
              const SizedBox(height: 8),
              TextButton.icon(
                onPressed: onSignOut,
                icon: const Icon(Icons.logout_rounded),
                label: Text(isArabic ? 'تسجيل الخروج' : tr('Sign out')),
              ),
            ],
          ),
        ),
      ),
    ),
  );
}
