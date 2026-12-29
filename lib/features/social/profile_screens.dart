import 'dart:async';

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/phone_number.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/words.dart';
import '../food/home_cooks.dart';
import '../journal/journal_repository.dart';
import '../journal/journal_entry.dart';
import 'photo_source.dart';
import 'social_repository.dart';
import 'social_widgets.dart';

/// The one profile of a person: picture, posts, followers. Their own also has
/// their private memories, and Settings behind the gear.
class SocialProfileScreen extends StatefulWidget {
  const SocialProfileScreen({super.key, required this.userId});
  final String userId;
  @override
  State<SocialProfileScreen> createState() => _SocialProfileScreenState();
}

class _SocialProfileScreenState extends State<SocialProfileScreen> {
  SocialProfile? _profile;
  ({int posts, int followers, int following, bool followed})? _counts;
  List<SocialPost> _posts = [];
  List<JournalEntry> _private = [];
  HomeCook? _cook;
  Object? _error;
  bool _loading = true, _busy = false, _showPrivate = false, _blocked = false;
  SocialRepository get _repo => SocialRepository.instance;
  bool get _mine => widget.userId == _repo.myId;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (widget.userId.isEmpty) return;
    try {
      final profile = await _repo.profile(widget.userId);
      if (mounted) {
        setState(() {
          _profile = profile;
          _error = null;
        });
      }
      if (profile != null) {
        final counts = await _repo.counts(widget.userId);
        final blocked =
            !_mine && (await _repo.blockedIds()).contains(widget.userId);
        final posts =
            blocked ? <SocialPost>[] : await _repo.postsOf(widget.userId);
        if (mounted) {
          setState(() {
            _counts = counts;
            _blocked = blocked;
            _posts = posts;
          });
        }
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
    try {
      final cook = await HomeCookRepository.instance.of(widget.userId);
      if (mounted) setState(() => _cook = cook);
    } catch (_) {
      // Only adds a line to the profile.
    }
    if (_mine) {
      final all = await JournalRepository.instance.loadMine();
      if (mounted) {
        setState(() => _private = all.where((e) => !e.isShared).toList());
      }
    }
  }

  Future<void> _follow() async {
    final counts = _counts;
    if (_busy || counts == null) return;
    final follow = !counts.followed;
    setState(() {
      _busy = true;
      _counts = (
        posts: counts.posts,
        followers: counts.followers + (follow ? 1 : -1),
        following: counts.following,
        followed: follow,
      );
    });
    try {
      await _repo.follow(widget.userId, follow);
    } catch (e) {
      if (mounted) {
        setState(() => _counts = counts);
        socialFailure(context, e);
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _menu(String choice) async {
    final who = _profile!;
    switch (choice) {
      case 'report':
        await reportContent(context, 'profile', who.id);
      case 'block':
        if (await blockPerson(context, who)) await _load();
      case 'unblock':
        try {
          await _repo.block(who.id, false);
          await _load();
        } catch (e) {
          if (mounted) socialFailure(context, e);
        }
    }
  }

  void _people(bool followers) => Navigator.of(context).push(
    MaterialPageRoute(
      builder:
          (_) => FollowListScreen(userId: widget.userId, followers: followers),
    ),
  );

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final profile = _profile;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(
          profile == null ? '' : '@${profile.username}',
          textDirection: TextDirection.ltr,
        ),
        actions: [
          if (_mine) ...[
            IconButton(
              tooltip: ar ? 'منشور جديد' : tr('New post'),
              onPressed: () async {
                if (await context.push<bool>('/new-post') == true) {
                  await _load();
                }
              },
              icon: const Icon(Icons.add_box_outlined),
            ),
            IconButton(
              key: const Key('open_settings'),
              tooltip: ar ? 'الإعدادات' : tr('Settings'),
              onPressed: () => context.push('/settings'),
              icon: const Icon(Icons.settings_outlined),
            ),
          ] else if (profile != null)
            PopupMenuButton<String>(
              tooltip: ar ? 'خيارات' : tr('Options'),
              onSelected: _menu,
              itemBuilder:
                  (_) => [
                    PopupMenuItem(
                      value: _blocked ? 'unblock' : 'block',
                      child: Text(
                        _blocked
                            ? (ar ? 'إلغاء الحظر' : tr('Unblock'))
                            : (ar ? 'حظر' : tr('Block')),
                      ),
                    ),
                    PopupMenuItem(
                      value: 'report',
                      child: Text(ar ? 'إبلاغ' : tr('Report')),
                    ),
                  ],
            ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 620),
          child: RefreshIndicator(
            onRefresh: _load,
            child: CustomScrollView(
              physics: const AlwaysScrollableScrollPhysics(),
              slivers: [
                SliverToBoxAdapter(child: _header(ar)),
                if (profile != null && !_blocked) ...[
                  if (_mine)
                    SliverToBoxAdapter(
                      child: Padding(
                        padding: const EdgeInsets.fromLTRB(16, 6, 16, 12),
                        child: SegmentedButton<bool>(
                          segments: [
                            ButtonSegment(
                              value: false,
                              icon: const Icon(Icons.grid_on_rounded),
                              label: Text(ar ? 'المنشورات' : tr('Posts')),
                            ),
                            ButtonSegment(
                              value: true,
                              icon: const Icon(Icons.lock_outline_rounded),
                              label: Text(ar ? 'خاصة' : tr('Private')),
                            ),
                          ],
                          selected: {_showPrivate},
                          onSelectionChanged:
                              (v) => setState(() => _showPrivate = v.first),
                        ),
                      ),
                    ),
                  if (_showPrivate) _privateList(ar) else _grid(ar),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _header(bool ar) {
    final profile = _profile;
    if (profile == null) {
      if (_loading) {
        return const Padding(
          padding: EdgeInsets.all(60),
          child: Center(child: CircularProgressIndicator()),
        );
      }
      return Column(
        children: [
          if (_error != null)
            SocialRetry(error: _error!, onRetry: _load)
          else
            SocialEmpty(
              icon: Icons.person_off_outlined,
              title:
                  ar ? 'هذا الملف غير متاح' : tr('This profile is unavailable'),
            ),
          // Settings must stay within reach when the profile can't load.
          if (_mine)
            FilledButton(
              onPressed: () => context.push('/settings'),
              child: Text(ar ? 'الإعدادات' : tr('Settings')),
            ),
        ],
      );
    }
    final counts = _counts;
    return Padding(
      padding: const EdgeInsets.fromLTRB(18, 10, 18, 10),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              SocialAvatar(profile, radius: 42),
              const SizedBox(width: 12),
              for (final (value, label, tap) in [
                (counts?.posts, ar ? 'منشورات' : tr('posts'), null),
                (
                  counts?.followers,
                  ar ? 'متابعون' : tr('followers'),
                  () => _people(true),
                ),
                (
                  counts?.following,
                  ar ? 'يتابع' : tr('following'),
                  () => _people(false),
                ),
              ])
                Expanded(
                  child: InkWell(
                    borderRadius: BorderRadius.circular(12),
                    onTap: tap,
                    child: Padding(
                      padding: const EdgeInsets.symmetric(vertical: 8),
                      child: Column(
                        children: [
                          Text(
                            value == null ? '–' : '$value',
                            style: Theme.of(context).textTheme.titleLarge,
                          ),
                          FittedBox(
                            child: Text(
                              label,
                              style: const TextStyle(fontSize: 13),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
            ],
          ),
          const SizedBox(height: 12),
          Text(profile.name, style: Theme.of(context).textTheme.titleLarge),
          if (profile.bio.isNotEmpty) ...[
            const SizedBox(height: 4),
            Text(profile.bio),
          ],
          if (_cook case final cook?)
            if (cook.status == 'approved')
              Padding(
                padding: const EdgeInsets.only(top: 10),
                child: ActionChip(
                  avatar: const Icon(Icons.soup_kitchen_outlined, size: 18),
                  label: Text(
                    ar ? 'يطبخ للضيوف في بيته' : tr('Cooks for guests at home'),
                  ),
                  onPressed:
                      () => Navigator.of(context).push(
                        MaterialPageRoute(
                          builder: (_) => HomeCookScreen(cook: cook),
                        ),
                      ),
                ),
              ),
          if (_mine && profile.displayName.isEmpty)
            Padding(
              padding: const EdgeInsets.only(top: 10),
              child: Text(
                ar
                    ? 'أضف اسمك وصورتك ليعرفك الآخرون. حتى ذلك الحين يظهر اسم المستخدم فقط.'
                    : tr(
                      'Add your name and picture so people know you. Until then only your username shows.',
                    ),
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ),
          const SizedBox(height: 14),
          if (_mine)
            Row(
              children: [
                Expanded(
                  child: OutlinedButton(
                    key: const Key('edit_profile'),
                    onPressed: () async {
                      await context.push('/profile/edit');
                      await _load();
                    },
                    child: Text(ar ? 'تعديل الملف' : tr('Edit profile')),
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: OutlinedButton(
                    onPressed: () => context.push('/portal-chats'),
                    child: Text(ar ? 'المحادثات' : tr('Messages')),
                  ),
                ),
              ],
            )
          else if (_blocked)
            OutlinedButton(
              onPressed: () => _menu('unblock'),
              child: Text(ar ? 'إلغاء الحظر' : tr('Unblock')),
            )
          else
            Row(
              children: [
                Expanded(
                  child:
                      counts?.followed ?? false
                          ? OutlinedButton(
                            onPressed: _busy ? null : _follow,
                            child: Text(ar ? 'تتابعه' : tr('Following')),
                          )
                          : FilledButton(
                            onPressed: _busy || counts == null ? null : _follow,
                            child: Text(ar ? 'متابعة' : tr('Follow')),
                          ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: OutlinedButton(
                    onPressed: () => context.push('/chat/${profile.id}'),
                    child: Text(ar ? 'مراسلة' : tr('Message')),
                  ),
                ),
              ],
            ),
        ],
      ),
    );
  }

  Widget _grid(bool ar) {
    if (_posts.isEmpty) {
      return SliverToBoxAdapter(
        child:
            _loading
                ? const SizedBox(height: 60)
                : SocialEmpty(
                  icon: Icons.photo_camera_outlined,
                  title: ar ? 'لا منشورات بعد' : tr('No posts yet'),
                  action:
                      _mine
                          ? FilledButton(
                            onPressed: () async {
                              if (await context.push<bool>('/new-post') ==
                                  true) {
                                await _load();
                              }
                            },
                            child: Text(
                              ar
                                  ? 'شارك أول صورة'
                                  : tr('Share your first photo'),
                            ),
                          )
                          : null,
                ),
      );
    }
    return SliverGrid.builder(
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 3,
        mainAxisSpacing: 2,
        crossAxisSpacing: 2,
        childAspectRatio: 4 / 5,
      ),
      itemCount: _posts.length,
      itemBuilder: (context, i) {
        final e = _posts[i].entry;
        final caption = postCaption(e);
        return Semantics(
          button: true,
          label: caption.isEmpty ? (ar ? 'منشور' : tr('Post')) : caption,
          child: InkWell(
            onTap: () async {
              await context.push('/post/${e.id}');
              await _load();
            },
            child:
                e.photoPath != null
                    ? PrivatePhoto(bucket: 'journal-media', path: e.photoPath!)
                    : ColoredBox(
                      color: Heritage.panel,
                      child: Padding(
                        padding: const EdgeInsets.all(8),
                        child: Center(
                          child: Text(
                            caption,
                            maxLines: 5,
                            overflow: TextOverflow.ellipsis,
                            textAlign: TextAlign.center,
                            style: const TextStyle(
                              color: Heritage.cream,
                              fontSize: 13,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ),
                      ),
                    ),
          ),
        );
      },
    );
  }

  Widget _privateList(bool ar) => SliverList.list(
    children: [
      Padding(
        padding: const EdgeInsets.symmetric(horizontal: 18),
        child: Text(
          ar
              ? 'ذكريات من مذكراتك لا يراها غيرك.'
              : tr('Memories from your travel journal that only you can see.'),
          style: Theme.of(context).textTheme.bodySmall,
        ),
      ),
      for (final e in _private.take(20))
        ListTile(
          leading: const Icon(Icons.auto_stories_outlined),
          title: Text(e.title, maxLines: 1, overflow: TextOverflow.ellipsis),
          subtitle: Text(
            [
              timeAgo(e.createdAt, ar),
              if (postPlace(e, ar) case final place?) place,
            ].join(' · '),
          ),
          onTap: () => context.push('/social-journal'),
        ),
      Padding(
        padding: const EdgeInsets.all(18),
        child: OutlinedButton.icon(
          onPressed: () => context.push('/social-journal'),
          icon: const Icon(Icons.edit_note_rounded),
          label: Text(ar ? 'افتح مذكرات السفر' : tr('Open my travel journal')),
        ),
      ),
    ],
  );
}

class EditProfileScreen extends StatefulWidget {
  const EditProfileScreen({super.key});
  @override
  State<EditProfileScreen> createState() => _EditProfileScreenState();
}

class _EditProfileScreenState extends State<EditProfileScreen> {
  final _form = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _username = TextEditingController();
  final _bio = TextEditingController();
  final _phone = TextEditingController();
  SocialProfile? _profile;
  Object? _error;
  String? _taken;
  bool _busy = true;
  SocialRepository get _repo => SocialRepository.instance;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    for (final c in [_name, _username, _bio, _phone]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _load() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final me = await _repo.profile(_repo.myId!);
      final phone = await _repo.myPhone();
      final meta =
          Supabase.instance.client.auth.currentUser?.userMetadata ?? const {};
      if (!mounted) return;
      setState(() {
        _profile = me;
        // Older accounts: filled in from the account, public only once saved.
        _name.text =
            (me?.displayName.isNotEmpty ?? false)
                ? me!.displayName
                : meta['full_name']?.toString() ?? '';
        _username.text = me?.username ?? '';
        _bio.text =
            (me?.bio.isNotEmpty ?? false)
                ? me!.bio
                : meta['bio']?.toString() ?? '';
        _phone.text = phone ?? '';
      });
    } catch (e) {
      if (mounted) setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _picture() async {
    final photo = await choosePhoto(context, maxSide: 800);
    if (photo == null || !mounted) return;
    setState(() => _busy = true);
    try {
      await _repo.setAvatar(photo);
      final me = await _repo.profile(_repo.myId!);
      if (mounted) setState(() => _profile = me);
    } catch (e) {
      if (mounted) socialFailure(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _save() async {
    setState(() => _taken = null);
    if (!(_form.currentState?.validate() ?? false)) return;
    setState(() => _busy = true);
    final name = _name.text.trim();
    try {
      await _repo.updateProfile(
        username: _username.text.trim().toLowerCase(),
        displayName: name,
        bio: _bio.text.trim(),
      );
      await _repo.setPhone(
        _phone.text.trim().isEmpty ? null : normalizePhone(_phone.text),
      );
      final db = Supabase.instance.client;
      await db
          .from('profiles')
          .update({'full_name': name})
          .eq('id', _repo.myId!);
      await db.auth.updateUser(
        UserAttributes(data: {'full_name': name, 'bio': _bio.text.trim()}),
      );
      if (!mounted) return;
      showNotice(context, 'Profile saved.', 'تم حفظ الملف الشخصي.');
      Navigator.of(context).maybePop();
    } on PostgrestException catch (e) {
      if (!mounted) return;
      if (e.code == '23505') {
        setState(
          () =>
              _taken = context.say(
                'This username is taken.',
                'اسم المستخدم مستعمل.',
              ),
        );
        _form.currentState?.validate();
      } else {
        socialFailure(context, e);
      }
    } catch (e) {
      if (mounted) socialFailure(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final profile = _profile;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context, to: '/profile'),
        title: Text(ar ? 'تعديل الملف' : tr('Edit profile')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 520),
          child:
              profile == null
                  ? (_busy
                      ? const Center(child: CircularProgressIndicator())
                      : SingleChildScrollView(
                        child: SocialRetry(
                          error: _error ?? StateError('No profile'),
                          onRetry: _load,
                        ),
                      ))
                  : Form(
                    key: _form,
                    child: ListView(
                      padding: const EdgeInsets.all(20),
                      children: [
                        if (_busy) const LinearProgressIndicator(),
                        const SizedBox(height: 8),
                        Center(child: SocialAvatar(profile, radius: 52)),
                        TextButton(
                          onPressed: _busy ? null : _picture,
                          child: Text(
                            ar ? 'تغيير الصورة' : tr('Change picture'),
                          ),
                        ),
                        const SizedBox(height: 8),
                        TextFormField(
                          controller: _name,
                          maxLength: 80,
                          decoration: InputDecoration(
                            labelText: ar ? 'الاسم' : tr('Name'),
                          ),
                          validator:
                              (v) =>
                                  (v ?? '').trim().isEmpty
                                      ? (ar
                                          ? 'أدخل اسمك'
                                          : tr('Enter your name'))
                                      : null,
                        ),
                        const SizedBox(height: 10),
                        TextFormField(
                          controller: _username,
                          maxLength: 30,
                          autocorrect: false,
                          textDirection: TextDirection.ltr,
                          decoration: InputDecoration(
                            labelText: ar ? 'اسم المستخدم' : tr('Username'),
                            prefixText: '@',
                          ),
                          validator:
                              (v) =>
                                  _taken ??
                                  (RegExp(
                                        r'^[a-z0-9_.]{3,30}$',
                                      ).hasMatch((v ?? '').trim().toLowerCase())
                                      ? null
                                      : (ar
                                          ? 'من ٣ إلى ٣٠: أحرف إنجليزية وأرقام و _ و . فقط'
                                          : tr(
                                            '3–30 characters: English letters, numbers, _ and .',
                                          ))),
                        ),
                        const SizedBox(height: 10),
                        TextFormField(
                          controller: _bio,
                          maxLength: 300,
                          minLines: 2,
                          maxLines: 5,
                          decoration: InputDecoration(
                            labelText: ar ? 'نبذة عني' : tr('About me'),
                          ),
                        ),
                        const SizedBox(height: 10),
                        TextFormField(
                          key: const Key('profile_phone'),
                          controller: _phone,
                          keyboardType: TextInputType.phone,
                          textDirection: TextDirection.ltr,
                          decoration: InputDecoration(
                            labelText:
                                ar
                                    ? 'رقم الهاتف (خاص)'
                                    : tr('Phone number (private)'),
                            hintText: '0791234567',
                            helperText:
                                ar
                                    ? 'لا يظهر في ملفك. يراه أنت وفريق تراثي فقط.'
                                    : tr(
                                      'Not shown on your profile. Only you and the TouRathi team can see it.',
                                    ),
                            helperMaxLines: 2,
                          ),
                          validator:
                              (v) =>
                                  (v ?? '').trim().isEmpty ||
                                          normalizePhone(v!) != null
                                      ? null
                                      : (ar
                                          ? 'أدخل رقمًا صحيحًا'
                                          : tr('Enter a valid phone number')),
                        ),
                        const SizedBox(height: 18),
                        FilledButton(
                          key: const Key('save_profile'),
                          onPressed: _busy ? null : _save,
                          child: Text(ar ? 'حفظ' : tr('Save')),
                        ),
                        const SizedBox(height: 10),
                        Text(
                          ar
                              ? 'اسمك وصورتك ونبذتك يراها كل من لديه حساب في تراثي.'
                              : tr(
                                'Your name, picture and bio can be seen by everyone with a TouRathi account.',
                              ),
                          style: Theme.of(context).textTheme.bodySmall,
                        ),
                      ],
                    ),
                  ),
        ),
      ),
    );
  }
}

class FollowListScreen extends StatelessWidget {
  const FollowListScreen({
    super.key,
    required this.userId,
    required this.followers,
  });
  final String userId;
  final bool followers;

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        title: Text(
          followers
              ? (ar ? 'المتابعون' : tr('Followers'))
              : (ar ? 'يتابع' : tr('Following')),
        ),
      ),
      body: _PeopleList(
        load:
            () => SocialRepository.instance.followList(
              userId,
              followers: followers,
            ),
        empty: ar ? 'لا أحد بعد' : tr('Nobody yet'),
      ),
    );
  }
}

/// Finds people. With [picking] it returns the chosen person instead.
class PeopleScreen extends StatefulWidget {
  const PeopleScreen({super.key, this.picking = false});
  final bool picking;
  @override
  State<PeopleScreen> createState() => _PeopleScreenState();
}

class _PeopleScreenState extends State<PeopleScreen> {
  String _query = '';
  Timer? _wait;

  @override
  void dispose() {
    _wait?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context, to: '/portal-community'),
        title: Text(
          widget.picking
              ? (ar ? 'إرسال إلى' : tr('Send to'))
              : (ar ? 'ابحث عن أشخاص' : tr('Find people')),
        ),
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 6),
            child: TextField(
              onChanged: (v) {
                _wait?.cancel();
                _wait = Timer(const Duration(milliseconds: 350), () {
                  if (mounted) setState(() => _query = v);
                });
              },
              decoration: InputDecoration(
                prefixIcon: const Icon(Icons.search_rounded),
                hintText: ar ? 'الاسم أو اسم المستخدم' : tr('Name or username'),
              ),
            ),
          ),
          Expanded(
            child: _PeopleList(
              key: ValueKey(_query),
              load: () => SocialRepository.instance.searchPeople(_query),
              empty: ar ? 'لم نجد أحدًا' : tr('Nobody found'),
              onTap: widget.picking ? (p) => context.pop(p) : null,
            ),
          ),
        ],
      ),
    );
  }
}

class _PeopleList extends StatefulWidget {
  const _PeopleList({
    super.key,
    required this.load,
    required this.empty,
    this.onTap,
  });
  final Future<List<SocialProfile>> Function() load;
  final String empty;
  final ValueChanged<SocialProfile>? onTap;
  @override
  State<_PeopleList> createState() => _PeopleListState();
}

class _PeopleListState extends State<_PeopleList> {
  late Future<List<SocialProfile>> _people = widget.load();

  @override
  Widget build(BuildContext context) => FutureBuilder<List<SocialProfile>>(
    future: _people,
    builder: (context, s) {
      if (s.connectionState != ConnectionState.done) {
        return const Center(child: CircularProgressIndicator());
      }
      if (s.hasError) {
        return SingleChildScrollView(
          child: SocialRetry(
            error: s.error!,
            onRetry:
                () => setState(() {
                  _people = widget.load();
                }),
          ),
        );
      }
      if (s.data!.isEmpty) {
        return SingleChildScrollView(
          child: SocialEmpty(
            icon: Icons.person_search_outlined,
            title: widget.empty,
          ),
        );
      }
      return ListView(
        children: [
          for (final p in s.data!)
            PersonTile(
              p,
              onTap: widget.onTap == null ? null : () => widget.onTap!(p),
            ),
        ],
      );
    },
  );
}

/// Who liked, commented or started following.
class SocialActivityScreen extends StatefulWidget {
  const SocialActivityScreen({super.key});
  @override
  State<SocialActivityScreen> createState() => _SocialActivityScreenState();
}

class _SocialActivityScreenState extends State<SocialActivityScreen> {
  late Future<List<ActivityItem>> _items = SocialRepository.instance.activity();

  Future<void> _reload() async {
    final next = SocialRepository.instance.activity();
    setState(() {
      _items = next;
    });
    try {
      await next;
    } catch (_) {
      // Shown by the builder.
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    String line(ActivityItem i) => switch (i.kind) {
      ActivityKind.like => ar ? 'أعجبه منشورك' : tr('liked your post'),
      ActivityKind.comment =>
        ar ? 'علّق: ${i.text ?? ''}' : tr('commented: {0}', [i.text ?? '']),
      ActivityKind.follow => ar ? 'بدأ بمتابعتك' : tr('started following you'),
    };
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context, to: '/portal-community'),
        title: Text(ar ? 'الإشعارات' : tr('Activity')),
      ),
      body: RefreshIndicator(
        onRefresh: _reload,
        child: FutureBuilder<List<ActivityItem>>(
          future: _items,
          builder: (context, s) {
            if (s.connectionState != ConnectionState.done && !s.hasData) {
              return const Center(child: CircularProgressIndicator());
            }
            final items = s.data ?? const <ActivityItem>[];
            return ListView(
              physics: const AlwaysScrollableScrollPhysics(),
              children: [
                if (s.hasError)
                  SocialRetry(error: s.error!, onRetry: _reload)
                else if (items.isEmpty)
                  SocialEmpty(
                    icon: Icons.favorite_border_rounded,
                    title: ar ? 'لا جديد بعد' : tr('Nothing yet'),
                    detail:
                        ar
                            ? 'ستظهر هنا الإعجابات والتعليقات والمتابعون.'
                            : tr(
                              'Likes, comments and new followers appear here.',
                            ),
                  ),
                for (final i in items)
                  ListTile(
                    leading: InkWell(
                      onTap: () => openProfile(context, i.who.id),
                      child: SocialAvatar(i.who, radius: 22),
                    ),
                    title: Text.rich(
                      TextSpan(
                        children: [
                          TextSpan(
                            text: '${i.who.name} ',
                            style: const TextStyle(fontWeight: FontWeight.w700),
                          ),
                          TextSpan(text: line(i)),
                        ],
                      ),
                      maxLines: 3,
                      overflow: TextOverflow.ellipsis,
                    ),
                    subtitle: Text(timeAgo(i.at, ar)),
                    onTap:
                        () =>
                            i.postId == null
                                ? openProfile(context, i.who.id)
                                : context.push('/post/${i.postId}'),
                  ),
              ],
            );
          },
        ),
      ),
    );
  }
}
