import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:image_picker/image_picker.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/auth_redirects.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../core/widgets/app_back_leading.dart';

class AccountScreen extends StatefulWidget {
  const AccountScreen({super.key});

  @override
  State<AccountScreen> createState() => _AccountScreenState();
}

class _AccountScreenState extends State<AccountScreen> {
  final _name = TextEditingController();
  final _bio = TextEditingController();
  final _client = Supabase.instance.client;
  bool _busy = true;
  String? _photo;
  String _role = 'tourist';
  String? _error;

  String get _uid => _client.auth.currentUser!.id;
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : en;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _name.dispose();
    _bio.dispose();
    super.dispose();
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
      _name.text =
          (profile?['full_name'] ?? meta['full_name'] ?? '').toString();
      _bio.text = (meta['bio'] ?? '').toString();
      _role = (role?['role'] ?? 'tourist').toString();
      final path = meta['avatar_path'];
      if (path is String && path.startsWith('$_uid/')) {
        _photo = await _client.storage
            .from('profile-avatars')
            .createSignedUrl(path, 3600);
      }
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

  Future<void> _avatar() => _action(() async {
    final file = await ImagePicker().pickImage(
      source: ImageSource.gallery,
      maxWidth: 1000,
      maxHeight: 1000,
      imageQuality: 85,
    );
    if (file == null) return;
    final bytes = await file.readAsBytes();
    final name = file.name.toLowerCase();
    final mime =
        file.mimeType ??
        (name.endsWith('.png')
            ? 'image/png'
            : name.endsWith('.webp')
            ? 'image/webp'
            : 'image/jpeg');
    if (bytes.length > 5 * 1024 * 1024 ||
        !['image/jpeg', 'image/png', 'image/webp'].contains(mime)) {
      _notice(
        t(
          'Choose a JPEG, PNG or WebP under 5 MB.',
          'اختر صورة أقل من ٥ ميغابايت.',
        ),
      );
      return;
    }
    final path = '$_uid/avatar';
    await _client.storage
        .from('profile-avatars')
        .uploadBinary(
          path,
          bytes,
          fileOptions: FileOptions(contentType: mime, upsert: true),
        );
    await _client.auth.updateUser(UserAttributes(data: {'avatar_path': path}));
    final url = await _client.storage
        .from('profile-avatars')
        .createSignedUrl(path, 3600);
    if (mounted) setState(() => _photo = url);
  });

  Future<void> _save() => _action(() async {
    final name = _name.text.trim();
    if (name.isEmpty || name.length > 80 || _bio.text.length > 300) {
      _notice(
        t(
          'Enter a name and a bio under 300 characters.',
          'أدخل الاسم ونبذة قصيرة.',
        ),
      );
      return;
    }
    await _client
        .from('profiles')
        .update({'full_name': name})
        .eq('id', _uid)
        .select('id')
        .single();
    await _client.auth.updateUser(
      UserAttributes(data: {'full_name': name, 'bio': _bio.text.trim()}),
    );
    _notice(t('Profile saved', 'تم حفظ الملف الشخصي'));
  });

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
        leading: appBackLeading(context),
        title: Text(t('Profile & settings', 'الملف الشخصي والإعدادات')),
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
              _profileHero(email),
              const SizedBox(height: 20),
              _sectionTitle(context, t('ABOUT YOU', 'معلوماتك')),
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    children: [
                      TextField(
                        controller: _name,
                        maxLength: 80,
                        decoration: InputDecoration(
                          labelText: t('Full name', 'الاسم الكامل'),
                        ),
                        onChanged: (_) => setState(() {}),
                      ),
                      const SizedBox(height: 8),
                      TextField(
                        controller: _bio,
                        maxLength: 300,
                        maxLines: 3,
                        decoration: InputDecoration(
                          labelText: t('About me', 'نبذة عني'),
                        ),
                      ),
                      const SizedBox(height: 8),
                      SizedBox(
                        width: double.infinity,
                        child: FilledButton.icon(
                          onPressed: _busy ? null : _save,
                          icon: const Icon(Icons.check_rounded),
                          label: Text(t('Save profile', 'حفظ الملف الشخصي')),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 22),
              _sectionTitle(context, t('PREFERENCES', 'التفضيلات')),
              Card(
                child: Column(
                  children: [
                    SwitchListTile(
                      value: app.isArabic,
                      onChanged: (_) => app.toggleLanguage(),
                      secondary: const Icon(Icons.translate_rounded),
                      title: Text(t('Arabic language', 'اللغة العربية')),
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
                    Padding(
                      padding: const EdgeInsets.fromLTRB(18, 0, 18, 16),
                      child: Text(
                        t(
                          'Your profile photo is private. Journal visibility is chosen when posting.',
                          'صورتك خاصة ويمكن تحديد خصوصية المذكرات.',
                        ),
                        style: Theme.of(context).textTheme.bodySmall,
                      ),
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
                          if (context.mounted) context.go('/login');
                        }),
                icon: const Icon(Icons.logout_rounded),
                label: Text(t('Sign out', 'تسجيل الخروج')),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _profileHero(String email) => Container(
    padding: const EdgeInsets.all(20),
    decoration: BoxDecoration(
      gradient: AppColors.nightGradient,
      borderRadius: BorderRadius.circular(26),
    ),
    child: Row(
      children: [
        CircleAvatar(
          radius: 36,
          backgroundColor: Colors.white.withValues(alpha: .12),
          foregroundImage: _photo == null ? null : NetworkImage(_photo!),
          onForegroundImageError: _photo == null ? null : (_, __) {},
          child: const Icon(
            Icons.person_outline_rounded,
            size: 34,
            color: Colors.white,
          ),
        ),
        const SizedBox(width: 16),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                _name.text.isEmpty
                    ? t('Your profile', 'ملفك الشخصي')
                    : _name.text,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 18,
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                email,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(color: Colors.white70, fontSize: 12),
              ),
              const SizedBox(height: 9),
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 5,
                ),
                decoration: BoxDecoration(
                  color: AppColors.desertGold.withValues(alpha: .16),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Text(
                  switch (_role) {
                    'tourist' => t('TOURIST', 'سائح'),
                    'organizer' => t('ORGANIZER', 'منظم'),
                    'seller' => t('SELLER', 'بائع'),
                    'admin' => t('ADMIN', 'مدير'),
                    _ => _role.toUpperCase(),
                  },
                  style: const TextStyle(
                    color: AppColors.desertGold,
                    fontSize: 11,
                    fontWeight: FontWeight.w800,
                    letterSpacing: 1,
                  ),
                ),
              ),
            ],
          ),
        ),
        IconButton(
          tooltip: t('Change photo', 'تغيير الصورة'),
          onPressed: _busy ? null : _avatar,
          icon: const Icon(Icons.camera_alt_outlined, color: Colors.white),
        ),
      ],
    ),
  );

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
