import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../shell/main_shell.dart';
import 'organizer_portal.dart';
import 'admin_portal.dart';

class RolePortal extends StatefulWidget {
  const RolePortal({super.key, this.requiredRole});
  final String? requiredRole;

  @override
  State<RolePortal> createState() => _RolePortalState();
}

class _RolePortalState extends State<RolePortal> {
  late Future<String> _role;

  @override
  void initState() {
    super.initState();
    _role = _load();
  }

  Future<String> _load() async {
    final client = Supabase.instance.client;
    final user = client.auth.currentUser;
    if (user == null) throw StateError('Sign in required');
    final row =
        await client
            .from('account_roles')
            .select('role')
            .eq('user_id', user.id)
            .single();
    final role = row['role'] as String;
    if (!['tourist', 'organizer', 'seller', 'admin'].contains(role)) {
      throw StateError('Unknown role');
    }
    return role;
  }

  Future<void> _signOut() async {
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
        if (snapshot.hasError) {
          page = _AccessRecovery(
            key: const ValueKey('role-recovery'),
            isArabic: isArabic,
            onRetry: () => setState(() => _role = _load()),
            onSignOut: _signOut,
          );
        } else if (!snapshot.hasData) {
          page = _RoleLoading(
            key: const ValueKey('role-loading'),
            isArabic: isArabic,
          );
        } else if (widget.requiredRole != null && snapshot.data != widget.requiredRole) {
          final portalName = switch (widget.requiredRole) {
            'tourist' => isArabic ? 'بوابة السائح' : 'Tourist portal',
            'organizer' => isArabic ? 'بوابة المنظم' : 'Organizer portal',
            _ => isArabic ? 'بوابة الإدارة' : 'Administrator portal',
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
                  Text(isArabic ? 'هذا الحساب غير مخول للدخول إلى هذه البوابة.' : 'This account is not authorized to access this portal.', textAlign: TextAlign.center),
                  const SizedBox(height: 20),
                  FilledButton(onPressed: _signOut, child: Text(isArabic ? 'تسجيل الدخول بحساب آخر' : 'Sign in with another account')),
                  TextButton(onPressed: () => context.go('/main'), child: Text(isArabic ? 'فتح بوابة حسابي' : 'Open my account portal')),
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
          page = _ManagementPortal(
            key: ValueKey('management-${snapshot.data}'),
            role: snapshot.data!,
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
              isArabic ? 'جارٍ تجهيز رحلتك' : 'Preparing your TouRathi',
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
  });
  final bool isArabic;
  final VoidCallback onRetry;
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
                          : 'We couldn’t verify access',
                      textAlign: TextAlign.center,
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                    const SizedBox(height: 8),
                    Text(
                      isArabic
                          ? 'تحقق من اتصالك وحاول مرة أخرى.'
                          : 'Check your connection and try again. Your account is still safe.',
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        color: ink.withValues(alpha: .66),
                        height: 1.45,
                      ),
                    ),
                    const SizedBox(height: 22),
                    SizedBox(
                      width: double.infinity,
                      child: FilledButton.icon(
                        onPressed: onRetry,
                        icon: const Icon(Icons.refresh_rounded),
                        label: Text(isArabic ? 'إعادة المحاولة' : 'Try again'),
                      ),
                    ),
                    TextButton(
                      onPressed: onSignOut,
                      child: Text(isArabic ? 'تسجيل الخروج' : 'Sign out'),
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

class _ManagementPortal extends StatelessWidget {
  const _ManagementPortal({
    super.key,
    required this.role,
    required this.isArabic,
    required this.onSignOut,
  });
  final String role;
  final bool isArabic;
  final VoidCallback onSignOut;

  @override
  Widget build(BuildContext context) {
    final title = switch (role) {
      'organizer' => isArabic ? 'بوابة المنظم' : 'Organizer portal',
      'seller' => isArabic ? 'بوابة البائع' : 'Seller portal',
      _ => isArabic ? 'بوابة الإدارة' : 'Administration portal',
    };
    final features = switch (role) {
      'organizer' => [
        (
          'Trip management',
          'Plan and manage your published journeys',
          Icons.route_outlined,
        ),
        (
          'Events',
          'Create events and manage attendance',
          Icons.event_available_outlined,
        ),
        (
          'Bookings',
          'Review participants and reservations',
          Icons.confirmation_number_outlined,
        ),
        (
          'Announcements',
          'Share updates with your travelers',
          Icons.campaign_outlined,
        ),
      ],
      'seller' => [
        (
          'Product catalog',
          'Organize your local products',
          Icons.inventory_2_outlined,
        ),
        (
          'Inventory',
          'Keep your listings up to date',
          Icons.storefront_outlined,
        ),
        ('Orders', 'Review your customer orders', Icons.receipt_long_outlined),
        ('Sales', 'Follow your marketplace activity', Icons.insights_outlined),
      ],
      _ => [
        (
          'User management',
          'Review account access',
          Icons.manage_accounts_outlined,
        ),
        (
          'Role approvals',
          'Manage partner permissions',
          Icons.verified_user_outlined,
        ),
        ('Destinations', 'Maintain the Jordan directory', Icons.place_outlined),
        (
          'Community',
          'Support a welcoming travel community',
          Icons.groups_outlined,
        ),
      ],
    };

    return Scaffold(
      appBar: AppBar(
        title: Text(title),
        actions: [
          IconButton(
            tooltip: isArabic ? 'إعدادات الحساب' : 'Account settings',
            onPressed: () => context.push('/profile'),
            icon: const Icon(Icons.settings_outlined),
          ),
          const SizedBox(width: 8),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(20, 12, 20, 28),
        children: [
          Container(
            padding: const EdgeInsets.all(22),
            decoration: BoxDecoration(
              gradient: AppColors.nightGradient,
              borderRadius: BorderRadius.circular(28),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    const Icon(
                      Icons.auto_awesome_rounded,
                      color: AppColors.desertGold,
                    ),
                    const SizedBox(width: 8),
                    Text(
                      isArabic ? 'مساحة الشركاء' : 'YOUR PARTNER WORKSPACE',
                      style: const TextStyle(
                        color: AppColors.desertGold,
                        fontSize: 10,
                        fontWeight: FontWeight.w800,
                        letterSpacing: 1.35,
                      ),
                    ),
                    const Spacer(),
                    const Icon(
                      Icons.verified_rounded,
                      color: Color(0xFF9CC2A6),
                      size: 18,
                    ),
                  ],
                ),
                const SizedBox(height: 18),
                Text(
                  title,
                  style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                    color: Colors.white,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 7),
                Text(
                  isArabic
                      ? 'تم التحقق من صلاحياتك. مساحة العمل قيد التجهيز.'
                      : 'Your access is verified. Your management workspace is being prepared.',
                  style: const TextStyle(color: Colors.white70, height: 1.45),
                ),
              ],
            ),
          ),
          const SizedBox(height: 26),
          Text(
            isArabic ? 'الأدوات' : 'WORKSPACE TOOLS',
            style: Theme.of(context).textTheme.labelSmall?.copyWith(
              letterSpacing: 1.35,
              fontWeight: FontWeight.w800,
            ),
          ),
          const SizedBox(height: 10),
          for (final feature in features)
            Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: Card(
                child: ListTile(
                  contentPadding: const EdgeInsets.symmetric(
                    horizontal: 16,
                    vertical: 7,
                  ),
                  leading: Container(
                    width: 42,
                    height: 42,
                    decoration: BoxDecoration(
                      color: AppColors.forest.withValues(alpha: .09),
                      borderRadius: BorderRadius.circular(14),
                    ),
                    child: Icon(feature.$3, color: AppColors.forest, size: 21),
                  ),
                  title: Text(
                    feature.$1,
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                  subtitle: Padding(
                    padding: const EdgeInsets.only(top: 3),
                    child: Text(feature.$2),
                  ),
                  trailing: const Icon(Icons.lock_clock_outlined, size: 18),
                ),
              ),
            ),
          const SizedBox(height: 12),
          OutlinedButton.icon(
            onPressed: onSignOut,
            icon: const Icon(Icons.logout_rounded),
            label: Text(isArabic ? 'تسجيل الخروج' : 'Sign out'),
          ),
        ],
      ),
    );
  }
}
