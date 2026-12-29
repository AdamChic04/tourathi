import 'dart:async';

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/words.dart';
import 'post_widgets.dart';
import 'social_repository.dart';
import 'social_widgets.dart';
import 'story_screens.dart';

/// Stories on top, posts below, like the photo apps people already know.
class FeedScreen extends StatefulWidget {
  const FeedScreen({super.key, this.onOpenMenu});
  final VoidCallback? onOpenMenu;
  @override
  State<FeedScreen> createState() => _FeedScreenState();
}

class _FeedScreenState extends State<FeedScreen> {
  final _scroll = ScrollController();
  List<SocialPost> _posts = [];
  List<StoryGroup> _stories = [];
  SocialProfile? _me;
  Object? _error;
  bool _loading = true, _more = true, _loadingMore = false, _following = false;
  int _unread = 0, _request = 0;
  SocialRepository get _repo => SocialRepository.instance;

  @override
  void initState() {
    super.initState();
    _scroll.addListener(() {
      if (_scroll.position.extentAfter < 900) _loadMore();
    });
    if (SignInGate.signedIn) {
      _load();
      unawaited(_repo.removeOldStories());
    }
  }

  @override
  void dispose() {
    _scroll.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    final request = ++_request;
    if (_posts.isEmpty) setState(() => _loading = true);
    unawaited(_loadStories());
    unawaited(
      _repo.unreadMessages().then((n) {
        if (mounted) setState(() => _unread = n);
      }),
    );
    try {
      final posts = await _repo.feed(following: _following);
      if (!mounted || request != _request) return;
      setState(() {
        _posts = posts;
        _more = posts.length == SocialRepository.pageSize;
        _error = null;
      });
    } catch (e) {
      if (mounted && request == _request) setState(() => _error = e);
    } finally {
      if (mounted && request == _request) setState(() => _loading = false);
    }
  }

  Future<void> _loadStories() async {
    try {
      final me = await _repo.profile(_repo.myId!);
      if (mounted) setState(() => _me = me);
    } catch (_) {
      // The row then shows a plain picture.
    }
    try {
      final stories = await _repo.stories();
      if (mounted) setState(() => _stories = stories);
    } catch (_) {
      // Posts are still worth showing without the stories row.
    }
  }

  Future<void> _loadMore() async {
    if (_loadingMore || !_more || _posts.isEmpty || _loading) return;
    final request = _request;
    _loadingMore = true;
    try {
      final next = await _repo.feed(
        following: _following,
        before: _posts.last.entry.createdAt,
      );
      if (!mounted || request != _request) return;
      final known = {for (final p in _posts) p.entry.id};
      setState(() {
        _posts = [
          ..._posts,
          for (final p in next)
            if (!known.contains(p.entry.id)) p,
        ];
        _more = next.length == SocialRepository.pageSize;
      });
    } catch (_) {
      // Scrolling again asks again.
    } finally {
      _loadingMore = false;
    }
  }

  void _show(bool following) {
    if (following == _following) return;
    setState(() {
      _following = following;
      _posts = [];
      _error = null;
    });
    _load();
  }

  Future<void> _newPost() async {
    if (await context.push<bool>('/new-post') == true && mounted) {
      if (_scroll.hasClients) _scroll.jumpTo(0);
      await _load();
    }
  }

  Future<void> _newStory() async {
    final added = await Navigator.of(context).push<bool>(
      MaterialPageRoute(
        fullscreenDialog: true,
        builder: (_) => const StoryComposer(),
      ),
    );
    if (added == true && mounted) await _loadStories();
  }

  Future<void> _create() async {
    final choice = await showModalBottomSheet<String>(
      context: context,
      showDragHandle: true,
      useSafeArea: true,
      builder:
          (s) => Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              ListTile(
                key: const Key('create_post'),
                leading: const Icon(Icons.grid_on_rounded),
                title: Text(context.say('Post', 'منشور')),
                subtitle: Text(
                  context.say('Stays on your profile', 'يبقى في ملفك الشخصي'),
                ),
                onTap: () => Navigator.pop(s, 'post'),
              ),
              ListTile(
                key: const Key('create_story'),
                leading: const Icon(Icons.add_circle_outline_rounded),
                title: Text(context.say('Story', 'قصة')),
                subtitle: Text(
                  context.say('Disappears after 24 hours', 'تختفي بعد ٢٤ ساعة'),
                ),
                onTap: () => Navigator.pop(s, 'story'),
              ),
              const SizedBox(height: 12),
            ],
          ),
    );
    if (!mounted) return;
    if (choice == 'post') await _newPost();
    if (choice == 'story') await _newStory();
  }

  Future<void> _watch(int index) async {
    await Navigator.of(context).push<void>(
      MaterialPageRoute(
        fullscreenDialog: true,
        builder: (_) => StoryViewer(groups: _stories, start: index),
      ),
    );
    if (mounted) await _loadStories();
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    final signedIn = SignInGate.signedIn;
    return Scaffold(
      appBar: AppBar(
        leading:
            widget.onOpenMenu == null
                ? appBackLeading(context)
                : IconButton(
                  tooltip: ar ? 'القائمة' : tr('Menu'),
                  onPressed: widget.onOpenMenu,
                  icon: const Icon(Icons.menu_rounded),
                ),
        titleSpacing: 4,
        title: Text(
          ar ? 'المجتمع' : tr('Community'),
          style: tone.heading(ar, 23),
        ),
        actions: [
          if (signedIn) ...[
            IconButton(
              key: const Key('feed_create'),
              tooltip: ar ? 'منشور أو قصة جديدة' : tr('New post or story'),
              onPressed: _create,
              icon: const Icon(Icons.add_box_outlined),
            ),
            IconButton(
              tooltip: ar ? 'الإشعارات' : tr('Activity'),
              onPressed: () => context.push('/activity-feed'),
              icon: const Icon(Icons.favorite_border_rounded),
            ),
            IconButton(
              tooltip: ar ? 'المحادثات' : tr('Messages'),
              onPressed: () async {
                await context.push('/portal-chats');
                final n = await _repo.unreadMessages();
                if (mounted) setState(() => _unread = n);
              },
              icon: Badge(
                isLabelVisible: _unread > 0,
                label: Text('$_unread'),
                child: const Icon(Icons.send_outlined),
              ),
            ),
          ],
        ],
      ),
      body:
          !signedIn
              ? const SignInPage(
                en: 'See travelers’ stories and photos, and share your own',
                ar: 'شاهد قصص المسافرين وصورهم وشارك لحظاتك',
              )
              : Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 560),
                  child: RefreshIndicator(
                    onRefresh: _load,
                    child: ListView.builder(
                      controller: _scroll,
                      physics: const AlwaysScrollableScrollPhysics(),
                      itemCount: _posts.length + 2,
                      itemBuilder: (context, i) {
                        if (i == 0) return _top(ar);
                        if (i <= _posts.length) {
                          final post = _posts[i - 1];
                          return PostCard(
                            key: ValueKey(post.entry.id),
                            post: post,
                            onChanged:
                                (p) => setState(
                                  () =>
                                      _posts = [
                                        for (final q in _posts)
                                          q.entry.id == p.entry.id ? p : q,
                                      ],
                                ),
                            onRemoved:
                                ({author}) => setState(
                                  () =>
                                      _posts = [
                                        for (final q in _posts)
                                          if (author == null
                                              ? q.entry.id != post.entry.id
                                              : q.author.id != author)
                                            q,
                                      ],
                                ),
                          );
                        }
                        return _bottom(ar);
                      },
                    ),
                  ),
                ),
              ),
    );
  }

  Widget _top(bool ar) {
    final mine = _stories.where((g) => g.author.id == _repo.myId).firstOrNull;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        SizedBox(
          height: 112,
          child: ListView(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
            children: [
              _StoryBubble(
                label: ar ? 'قصتك' : tr('Your story'),
                profile: _me ?? const SocialProfile(id: '', username: '+'),
                seen: true,
                ring: mine != null,
                onTap:
                    mine == null
                        ? _newStory
                        : () => _watch(_stories.indexOf(mine)),
                onAdd: _newStory,
              ),
              for (final (i, g) in _stories.indexed)
                if (g != mine)
                  _StoryBubble(
                    label: g.author.name,
                    profile: g.author,
                    seen: g.allSeen,
                    onTap: () => _watch(i),
                  ),
            ],
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(14, 2, 14, 10),
          child: Wrap(
            spacing: 8,
            children: [
              ChoiceChip(
                label: Text(ar ? 'للجميع' : tr('For you')),
                selected: !_following,
                onSelected: (_) => _show(false),
              ),
              ChoiceChip(
                label: Text(ar ? 'أتابعهم' : tr('Following')),
                selected: _following,
                onSelected: (_) => _show(true),
              ),
              ActionChip(
                avatar: const Icon(Icons.search_rounded, size: 18),
                label: Text(ar ? 'ابحث عن أشخاص' : tr('Find people')),
                onPressed: () => context.push('/people'),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _bottom(bool ar) {
    if (_loading) {
      return const Padding(
        padding: EdgeInsets.all(40),
        child: Center(child: CircularProgressIndicator()),
      );
    }
    if (_error != null && _posts.isEmpty) {
      return SocialRetry(error: _error!, onRetry: _load);
    }
    if (_posts.isEmpty) {
      return SocialEmpty(
        icon: Icons.photo_camera_outlined,
        title:
            _following
                ? (ar ? 'تابع مسافرين آخرين' : tr('Follow other travelers'))
                : (ar ? 'شارك أول صورة' : tr('Share the first photo')),
        detail:
            _following
                ? (ar
                    ? 'ستظهر هنا منشورات من تتابعهم.'
                    : tr('Posts from the people you follow appear here.'))
                : (ar
                    ? 'أرنا الأردن كما رأيته.'
                    : tr('Show everyone Jordan the way you saw it.')),
        action: FilledButton.icon(
          onPressed: _following ? () => context.push('/people') : _newPost,
          icon: Icon(
            _following ? Icons.search_rounded : Icons.add_a_photo_outlined,
          ),
          label: Text(
            _following
                ? (ar ? 'ابحث عن أشخاص' : tr('Find people'))
                : (ar ? 'منشور جديد' : tr('New post')),
          ),
        ),
      );
    }
    return Padding(
      padding: const EdgeInsets.fromLTRB(20, 14, 20, 34),
      child: Center(
        child:
            _more
                ? const CircularProgressIndicator()
                : Text(
                  ar ? 'لقد شاهدت كل المنشورات.' : tr('You are all caught up.'),
                  style: Theme.of(context).textTheme.bodySmall,
                ),
      ),
    );
  }
}

class _StoryBubble extends StatelessWidget {
  const _StoryBubble({
    required this.label,
    required this.profile,
    required this.seen,
    required this.onTap,
    this.ring = true,
    this.onAdd,
  });
  final String label;
  final SocialProfile profile;
  final bool seen, ring;
  final VoidCallback onTap;
  final VoidCallback? onAdd;

  @override
  Widget build(BuildContext context) => SizedBox(
    width: 82,
    child: Semantics(
      button: true,
      child: InkWell(
        borderRadius: BorderRadius.circular(18),
        onTap: onTap,
        child: Column(
          children: [
            Stack(
              children: [
                if (ring)
                  StoryRing(
                    seen: seen,
                    child: SocialAvatar(profile, radius: 29),
                  )
                else
                  Padding(
                    padding: const EdgeInsets.all(6),
                    child: SocialAvatar(profile, radius: 29),
                  ),
                if (onAdd != null)
                  PositionedDirectional(
                    end: 0,
                    bottom: 0,
                    child: GestureDetector(
                      key: const Key('add_story'),
                      onTap: onAdd,
                      child: Container(
                        padding: const EdgeInsets.all(2),
                        decoration: BoxDecoration(
                          color: AppColors.desertGold,
                          shape: BoxShape.circle,
                          border: Border.all(
                            color: Theme.of(context).scaffoldBackgroundColor,
                            width: 2,
                          ),
                        ),
                        child: const Icon(
                          Icons.add_rounded,
                          size: 17,
                          color: AppColors.darkPage,
                        ),
                      ),
                    ),
                  ),
              ],
            ),
            const SizedBox(height: 3),
            Text(
              label,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(fontSize: 12, height: 1.2),
            ),
          ],
        ),
      ),
    ),
  );
}
