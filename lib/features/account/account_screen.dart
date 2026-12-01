import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:image_picker/image_picker.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/providers/app_provider.dart';

class AccountScreen extends StatefulWidget {
  const AccountScreen({super.key});
  @override
  State<AccountScreen> createState() => _AccountScreenState();
}
class _AccountScreenState extends State<AccountScreen> {
  final _name = TextEditingController();
  final _bio = TextEditingController();
  final _client = Supabase.instance.client;
  bool _busy = true, _notifications = true;
  String? _photo;
  String _role = 'tourist';
  String? _error;
  String get _uid => _client.auth.currentUser!.id;
  String t(String en, String ar) => context.read<AppProvider>().isArabic ? ar : en;
  @override
  void initState() { super.initState(); _load(); }
  @override
  void dispose() { _name.dispose(); _bio.dispose(); super.dispose(); }
  Future<void> _load() async {
    try {
      final user = _client.auth.currentUser!;
      final meta = user.userMetadata ?? {};
      final prefs = await SharedPreferences.getInstance();
      final profile = await _client.from('profiles').select('full_name').eq('id', user.id).maybeSingle();
      final role = await _client.from('account_roles').select('role').eq('user_id', user.id).maybeSingle();
      if (!mounted) return;
      _name.text = (profile?['full_name'] ?? meta['full_name'] ?? '').toString();
      _bio.text = (meta['bio'] ?? '').toString();
      _role = (role?['role'] ?? 'tourist').toString();
      _notifications = prefs.getBool('tourathi.notifications.$_uid') ?? true;
      final path = meta['avatar_path'];
      if (path is String && path.startsWith('$_uid/')) {
        _photo = await _client.storage.from('profile-avatars').createSignedUrl(path, 3600);
      }
      if (mounted) setState(() { _busy = false; _error = null; });
    } catch (_) { if (mounted) setState(() { _busy = false; _error = t('Some profile details could not load. Retry when connected.', 'تعذر تحميل بعض البيانات. حاول مجدداً.'); }); }
  }
  void _notice(String text) { if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text))); }
  Future<void> _action(Future<void> Function() action) async {
    setState(() => _busy = true);
    try { await action(); } catch (_) { _notice(t('Could not complete the change. Please retry.', 'تعذر حفظ التغيير. حاول مجدداً.')); }
    finally { if (mounted) setState(() => _busy = false); }
  }
  Future<void> _avatar() => _action(() async {
    final file = await ImagePicker().pickImage(source: ImageSource.gallery, maxWidth: 1000, maxHeight: 1000, imageQuality: 85);
    if (file == null) return;
    final bytes = await file.readAsBytes();
    final mime = file.mimeType ?? (file.name.toLowerCase().endsWith('.png') ? 'image/png' : file.name.toLowerCase().endsWith('.webp') ? 'image/webp' : 'image/jpeg');
    if (bytes.length > 5 * 1024 * 1024 || !['image/jpeg','image/png','image/webp'].contains(mime)) { _notice(t('Choose a JPEG, PNG or WebP under 5 MB.', 'اختر صورة أقل من ٥ ميغابايت.')); return; }
    final path = '$_uid/avatar';
    await _client.storage.from('profile-avatars').uploadBinary(path, bytes, fileOptions: FileOptions(contentType: mime, upsert: true));
    await _client.auth.updateUser(UserAttributes(data: {'avatar_path': path}));
    final url = await _client.storage.from('profile-avatars').createSignedUrl(path, 3600);
    if (mounted) setState(() => _photo = url);
  });
  Future<void> _save() => _action(() async {
    final name = _name.text.trim();
    if (name.isEmpty || name.length > 80 || _bio.text.length > 300) { _notice(t('Enter a name and a bio under 300 characters.', 'أدخل الاسم ونبذة قصيرة.')); return; }
    await _client.from('profiles').update({'full_name': name}).eq('id', _uid).select('id').single();
    await _client.auth.updateUser(UserAttributes(data: {'full_name': name, 'bio': _bio.text.trim()}));
    _notice(t('Profile saved', 'تم حفظ الملف الشخصي'));
  });
  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppProvider>();
    return Scaffold(
      appBar: AppBar(title: Text(t('Profile & settings','الملف الشخصي والإعدادات'))),
      body: Center(child: ConstrainedBox(constraints: const BoxConstraints(maxWidth: 620), child: ListView(padding: const EdgeInsets.all(20), children: [
        if (_busy) const LinearProgressIndicator(),
        if (_error != null) ListTile(title: Text(_error!), trailing: IconButton(onPressed: _busy ? null : _load, icon: const Icon(Icons.refresh))),
        Card(child: Padding(padding: const EdgeInsets.all(20), child: Column(children: [
          CircleAvatar(radius: 54, foregroundImage: _photo == null ? null : NetworkImage(_photo!), onForegroundImageError: _photo == null ? null : (_,__) {}, child: const Icon(Icons.person_outline, size: 52)),
          TextButton.icon(onPressed: _busy ? null : _avatar, icon: const Icon(Icons.photo_camera_outlined), label: Text(t('Change profile photo','تغيير الصورة الشخصية'))),
          Text(_client.auth.currentUser?.email ?? ''),
          Chip(label: Text(_role)),
          const SizedBox(height: 12),
          TextField(controller: _name, maxLength: 80, decoration: InputDecoration(labelText: t('Full name','الاسم الكامل'))),
          TextField(controller: _bio, maxLength: 300, maxLines: 3, decoration: InputDecoration(labelText: t('About me','نبذة عني'))),
          FilledButton(onPressed: _busy ? null : _save, child: Text(t('Save profile','حفظ الملف الشخصي'))),
        ]))),
        const SizedBox(height: 16),
        Text(t('Preferences','التفضيلات'), style: Theme.of(context).textTheme.titleLarge),
        SwitchListTile(value: app.isArabic, onChanged: (_) => app.toggleLanguage(), title: Text(t('Arabic language','اللغة العربية'))),
        SwitchListTile(value: app.themeMode == ThemeMode.dark, onChanged: (_) => app.toggleTheme(), title: Text(t('Dark mode','الوضع الداكن'))),
        SwitchListTile(value: _notifications, title: Text(t('Notification preference','تفضيلات الإشعارات')), subtitle: Text(t('Saved on this device; push delivery is not connected.','محفوظ على الجهاز؛ الإرسال غير متصل.')), onChanged: (v) async { await (await SharedPreferences.getInstance()).setBool('tourathi.notifications.$_uid', v); if (mounted) setState(() => _notifications = v); }),
        ListTile(leading: const Icon(Icons.lock_outline), title: Text(t('Send password reset email','إرسال رابط إعادة تعيين كلمة المرور')), onTap: _busy ? null : () => _action(() async { final email = _client.auth.currentUser?.email; if (email == null) return; await _client.auth.resetPasswordForEmail(email); _notice(t('Reset email requested','تم طلب رابط إعادة التعيين')); })),
        ListTile(leading: const Icon(Icons.privacy_tip_outlined), title: Text(t('Privacy','الخصوصية')), subtitle: Text(t('Your profile photo is private. Journal visibility is chosen when posting.','صورتك خاصة ويمكن تحديد خصوصية المذكرات.'))),
        ListTile(leading: const Icon(Icons.auto_stories_outlined), title: Text(t('My travel journal','مذكرات السفر')), onTap: () => context.push('/social-journal')),
        OutlinedButton.icon(key: const Key('account_sign_out'), onPressed: _busy ? null : () => _action(() async { await _client.auth.signOut(); if (mounted) context.go('/login'); }), icon: const Icon(Icons.logout), label: Text(t('Sign out','تسجيل الخروج'))),
      ]))),
    );
  }
}
