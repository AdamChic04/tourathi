import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/auth_redirects.dart';
import '../../core/auth/guest_data.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';

class AccountScreen extends StatefulWidget {
  const AccountScreen({super.key});

  @override
  State<AccountScreen> createState() => _AccountScreenState();
}

class _AccountScreenState extends State<AccountScreen> {
  String _name = '';
  final _client = Supabase.instance.client;
  bool _busy = true;
  String _role = 'tourist';
  String? _error;

  String get _uid => _client.auth.currentUser?.id ?? '';
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : tr(en);

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final user = _client.auth.currentUser!;
      final meta = user.userMetadata ?? {};
      final profile =
          await _client
              .from('profiles')
              .select('full_name')
              .eq('id', user.id)
              .maybeSingle();
      final role =
          await _client
              .from('account_roles')
              .select('role')
              .eq('user_id', user.id)
              .maybeSingle();
      if (!mounted) return;
      _name = (profile?['full_name'] ?? meta['full_name'] ?? '').toString();
      _role = (role?['role'] ?? 'tourist').toString();
      if (mounted)
        setState(() {
          _busy = false;
          _error = null;
        });
    } catch (_) {
      if (mounted) {
        setState(() {
          _busy = false;
          _error = t(
            'Some profile details could not load. Retry when connected.',
            'تعذر تحميل بعض البيانات. حاول مجدداً.',
          );
        });
      }
    }
  }

  void _notice(String text) {
    if (mounted) {
      ScaffoldMessenger.of(context)
        ..hideCurrentSnackBar()
        ..showSnackBar(SnackBar(content: Text(text)));
    }
  }

  Future<void> _action(Future<void> Function() action) async {
    setState(() => _busy = true);
    try {
      await action();
    } catch (_) {
      _notice(
        t(
          'Could not complete the change. Please retry.',
          'تعذر حفظ التغيير. حاول مجدداً.',
        ),
      );
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _delete() async {
    if (_role == 'admin') {
      _notice(
        t(
          'An administrator account cannot be deleted in the app.',
          'لا يمكن حذف حساب مدير من التطبيق.',
        ),
      );
      return;
    }
    final sure = await showDialog<bool>(
      context: context,
      builder: (_) => const DeleteAccountDialog(),
    );
    if (sure != true || !mounted) return;
    setState(() => _busy = true);
    final id = _uid;
    try {
      await SocialRepository.instance.deleteAccount();
      await GuestData.forget(id);
      if (mounted) context.go('/main');
    } catch (_) {
      if (mounted) {
        setState(() => _busy = false);
        _notice(
          t(
            'Your account was not deleted. Check your connection and try again.',
            'لم يُحذف حسابك. تحقق من الاتصال وحاول مجددًا.',
          ),
        );
      }
    }
  }

  Future<void> _sendPasswordReset() => _action(() async {
    final email = _client.auth.currentUser?.email;
    if (email == null) return;
    await _client.auth.resetPasswordForEmail(
      email,
      redirectTo: AuthRedirects.passwordReset,
    );
    _notice(t('Reset email requested', 'تم طلب رابط إعادة التعيين'));
  });

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppProvider>();
    final email = _client.auth.currentUser?.email ?? '';
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context, to: '/profile'),
        title: Text(t('Settings', 'الإعدادات')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 620),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(18, 12, 18, 30),
            children: [
              if (_busy)
                const Padding(
                  padding: EdgeInsets.only(bottom: 14),
                  child: LinearProgressIndicator(),
                ),
              if (_error != null)
                Card(
                  child: ListTile(
                    leading: const Icon(Icons.cloud_off_outlined),
                    title: Text(_error!),
                    trailing: IconButton(
                      onPressed: _busy ? null : _load,
                      icon: const Icon(Icons.refresh_rounded),
                    ),
                  ),
                ),
              Card(
                child: ListTile(
                  leading: const Icon(Icons.person_outline_rounded),
                  title: Text(_name.isEmpty ? email : _name),
                  subtitle: Text(
                    [
                      if (_name.isNotEmpty) email,
                      switch (_role) {
                        'organizer' => t('Organizer', 'منظم'),
                        'seller' => t('Seller', 'بائع'),
                        'admin' => t('Administrator', 'مدير'),
                        _ => t('Traveler', 'مسافر'),
                      },
                    ].join(' · '),
                  ),
                  trailing: TextButton(
                    onPressed: () async {
                      await context.push('/profile/edit');
                      await _load();
                    },
                    child: Text(t('Edit', 'تعديل')),
                  ),
                ),
              ),
              const SizedBox(height: 20),
              _sectionTitle(context, t('PREFERENCES', 'التفضيلات')),
              Card(
                child: Column(
                  children: [
                    ListTile(
                      key: const Key('settings_language'),
                      leading: const Icon(Icons.translate_rounded),
                      title: Text(t('Language', 'اللغة')),
                      subtitle: Text(app.language.name),
                      trailing: const Icon(Icons.chevron_right_rounded),
                      onTap: () => context.push('/language'),
                    ),
                    const Divider(height: 1, indent: 18, endIndent: 18),
                    SwitchListTile(
                      value: app.themeMode == ThemeMode.dark,
                      onChanged: (_) => app.toggleTheme(),
                      secondary: const Icon(Icons.dark_mode_outlined),
                      title: Text(t('Dark mode', 'الوضع الداكن')),
                    ),
                    const Divider(height: 1, indent: 18, endIndent: 18),
                    ListTile(
                      leading: const Icon(Icons.notifications_none_rounded),
                      title: Text(t('Travel updates', 'تحديثات السفر')),
                      subtitle: Text(
                        t(
                          'See booking and order status in the app. Phone notifications are not available yet.',
                          'تابع حالة الحجوزات والطلبات داخل التطبيق. إشعارات الهاتف غير متاحة بعد.',
                        ),
                      ),
                      trailing: const Icon(Icons.chevron_right_rounded),
                      onTap: () => context.push('/travel-updates'),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 22),
              _sectionTitle(
                context,
                t('ACCOUNT & PRIVACY', 'الحساب والخصوصية'),
              ),
              Card(
                child: Column(
                  children: [
                    ListTile(
                      leading: const Icon(Icons.lock_reset_rounded),
                      title: Text(
                        t('Password and security', 'كلمة المرور والأمان'),
                      ),
                      subtitle: Text(
                        t(
                          'Send a password reset link',
                          'إرسال رابط إعادة تعيين كلمة المرور',
                        ),
                      ),
                      trailing: const Icon(Icons.chevron_right_rounded),
                      onTap: _busy ? null : _sendPasswordReset,
                    ),
                    const Divider(height: 1, indent: 18, endIndent: 18),
                    ListTile(
                      leading: const Icon(Icons.auto_stories_outlined),
                      title: Text(t('My travel journal', 'مذكرات السفر')),
                      trailing: const Icon(Icons.chevron_right_rounded),
                      onTap: () => context.push('/social-journal'),
                    ),
                    ListTile(
                      leading: const Icon(Icons.photo_camera_outlined),
                      title: Text(
                        t(
                          'Photo credits and licences',
                          'مصادر الصور والتراخيص',
                        ),
                      ),
                      trailing: const Icon(Icons.chevron_right_rounded),
                      onTap:
                          () => showLicensePage(
                            context: context,
                            applicationName: 'TouRathi',
                          ),
                    ),
                    ListTile(
                      leading: const Icon(Icons.block_rounded),
                      title: Text(t('Blocked people', 'الأشخاص المحظورون')),
                      trailing: const Icon(Icons.chevron_right_rounded),
                      onTap:
                          () => Navigator.of(context).push(
                            MaterialPageRoute(
                              builder: (_) => const BlockedPeopleScreen(),
                            ),
                          ),
                    ),
                    ListTile(
                      leading: const Icon(Icons.privacy_tip_outlined),
                      title: Text(t('Privacy policy', 'سياسة الخصوصية')),
                      trailing: const Icon(Icons.chevron_right_rounded),
                      onTap: () => context.push('/privacy'),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 20),
              OutlinedButton.icon(
                key: const Key('account_sign_out'),
                onPressed:
                    _busy
                        ? null
                        : () => _action(() async {
                          await _client.auth.signOut();
                          if (context.mounted) context.go('/main');
                        }),
                icon: const Icon(Icons.logout_rounded),
                label: Text(t('Sign out', 'تسجيل الخروج')),
              ),
              const SizedBox(height: 10),
              TextButton(
                key: const Key('account_delete'),
                style: TextButton.styleFrom(
                  foregroundColor: Theme.of(context).colorScheme.error,
                ),
                onPressed: _busy ? null : _delete,
                child: Text(t('Delete my account', 'حذف حسابي')),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _sectionTitle(BuildContext context, String title) => Padding(
    padding: const EdgeInsets.fromLTRB(4, 0, 4, 9),
    child: Text(
      title,
      style: Theme.of(context).textTheme.labelSmall?.copyWith(
        letterSpacing: 1.3,
        fontWeight: FontWeight.w800,
      ),
    ),
  );
}

/// Says what is lost, and needs a deliberate step before it can be confirmed.
class DeleteAccountDialog extends StatefulWidget {
  const DeleteAccountDialog({super.key});
  @override
  State<DeleteAccountDialog> createState() => _DeleteAccountDialogState();
}

class _DeleteAccountDialogState extends State<DeleteAccountDialog> {
  bool _understood = false;

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return AlertDialog(
      title: Text(ar ? 'حذف حسابك؟' : tr('Delete your account?')),
      scrollable: true,
      content: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            ar
                ? 'سيُحذف نهائيًا: ملفك وصورك ومنشوراتك وقصصك ومذكراتك ومحادثاتك وحجوزاتك وعروضك ورقم هاتفك. لا يمكن التراجع عن ذلك.'
                : tr(
                  'This permanently deletes your profile, photos, posts, stories, journal, chats, bookings, listings and phone number. It cannot be undone.',
                ),
          ),
          const SizedBox(height: 8),
          Text(
            ar
                ? 'إن كان لديك حجز قادم فأخبر المضيف أو المنظم أولًا.'
                : tr(
                  'If you have an upcoming booking, tell the host or organizer first.',
                ),
          ),
          CheckboxListTile(
            key: const Key('delete_understood'),
            contentPadding: EdgeInsets.zero,
            controlAffinity: ListTileControlAffinity.leading,
            value: _understood,
            onChanged: (v) => setState(() => _understood = v ?? false),
            title: Text(
              ar ? 'أفهم أن هذا نهائي' : tr('I understand this is permanent'),
            ),
          ),
        ],
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context, false),
          child: Text(ar ? 'إبقاء الحساب' : tr('Keep my account')),
        ),
        FilledButton(
          key: const Key('delete_confirm'),
          style: FilledButton.styleFrom(
            backgroundColor: Theme.of(context).colorScheme.error,
            foregroundColor: Theme.of(context).colorScheme.onError,
          ),
          onPressed: _understood ? () => Navigator.pop(context, true) : null,
          child: Text(ar ? 'حذف' : tr('Delete')),
        ),
      ],
    );
  }
}

class BlockedPeopleScreen extends StatefulWidget {
  const BlockedPeopleScreen({super.key});
  @override
  State<BlockedPeopleScreen> createState() => _BlockedPeopleScreenState();
}

class _BlockedPeopleScreenState extends State<BlockedPeopleScreen> {
  late Future<List<SocialProfile>> _people = _load();

  Future<List<SocialProfile>> _load() async {
    final repo = SocialRepository.instance;
    final ids = await repo.blockedIds();
    final all = await repo.profiles(ids);
    return [for (final id in ids) all[id] ?? SocialProfile.unknown(id)];
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        title: Text(ar ? 'الأشخاص المحظورون' : tr('Blocked people')),
      ),
      body: FutureBuilder<List<SocialProfile>>(
        future: _people,
        builder: (context, s) {
          if (!s.hasData) {
            return const Center(child: CircularProgressIndicator());
          }
          return ListView(
            children: [
              if (s.data!.isEmpty)
                SocialEmpty(
                  icon: Icons.block_rounded,
                  title:
                      ar ? 'لم تحظر أحدًا' : tr('You have not blocked anyone'),
                ),
              for (final p in s.data!)
                PersonTile(
                  p,
                  onTap: () {},
                  trailing: TextButton(
                    onPressed: () async {
                      try {
                        await SocialRepository.instance.block(p.id, false);
                        if (mounted) {
                          setState(() {
                            _people = _load();
                          });
                        }
                      } catch (e) {
                        if (context.mounted) socialFailure(context, e);
                      }
                    },
                    child: Text(ar ? 'إلغاء الحظر' : tr('Unblock')),
                  ),
                ),
            ],
          );
        },
      ),
    );
  }
}
