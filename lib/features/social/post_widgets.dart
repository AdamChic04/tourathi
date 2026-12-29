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
import '../journal/journal_repository.dart';
import 'social_repository.dart';
import 'social_widgets.dart';

/// One post: who, photo, like / comment / send, caption.
class PostCard extends StatefulWidget {
  const PostCard({
    super.key,
    required this.post,
    required this.onChanged,
    required this.onRemoved,
  });
  final SocialPost post;
  final ValueChanged<SocialPost> onChanged;

  /// The post, or everything of its author, should leave the list.
  final void Function({String? author}) onRemoved;

  @override
  State<PostCard> createState() => _PostCardState();
}

class _PostCardState extends State<PostCard>
    with SingleTickerProviderStateMixin {
  late final AnimationController _heart = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 700),
  );
  bool _open = false, _saving = false;
  SocialRepository get _repo => SocialRepository.instance;
  SocialPost get post => widget.post;

  @override
  void dispose() {
    _heart.dispose();
    super.dispose();
  }

  /// Shows the change at once and takes it back if the server refuses.
  Future<void> _like(bool like) async {
    if (_saving || like == post.liked) return;
    _saving = true;
    final before = post;
    widget.onChanged(
      post.copyWith(liked: like, likes: post.likes + (like ? 1 : -1)),
    );
    try {
      await _repo.like(before.entry.id, like);
    } catch (e) {
      widget.onChanged(before);
      if (mounted) socialFailure(context, e);
    } finally {
      _saving = false;
    }
  }

  Future<void> _comments() async {
    final count = await showModalBottomSheet<int>(
      context: context,
      isScrollControlled: true,
      useSafeArea: true,
      showDragHandle: true,
      builder: (_) => CommentsSheet(post: post),
    );
    if (count != null && mounted) {
      widget.onChanged(post.copyWith(comments: count));
    }
  }

  Future<void> _send() async {
    final who = await context.push<SocialProfile>('/people?pick=1');
    if (who == null || !mounted) return;
    try {
      await _repo.send(who.id, postId: post.entry.id);
      if (mounted) {
        showNotice(
          context,
          tr('Sent to {0}.', [who.name]),
          'أُرسل إلى ${who.name}.',
        );
      }
    } catch (e) {
      if (mounted) socialFailure(context, e);
    }
  }

  Future<void> _menu() async {
    final mine = post.author.id == _repo.myId;
    final choice = await showModalBottomSheet<String>(
      context: context,
      showDragHandle: true,
      useSafeArea: true,
      builder:
          (s) => Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              for (final (key, icon, en, ar) in [
                if (mine) ...[
                  (
                    'edit',
                    Icons.edit_outlined,
                    'Edit in my journal',
                    'تعديل في مذكراتي',
                  ),
                  (
                    'delete',
                    Icons.delete_outline,
                    'Delete post',
                    'حذف المنشور',
                  ),
                ] else ...[
                  ('report', Icons.flag_outlined, 'Report post', 'الإبلاغ'),
                  (
                    'block',
                    Icons.block_rounded,
                    tr('Block {0}', [post.author.name]),
                    'حظر ${post.author.name}',
                  ),
                ],
              ])
                ListTile(
                  leading: Icon(icon),
                  title: Text(context.say(en, ar)),
                  onTap: () => Navigator.pop(s, key),
                ),
              const SizedBox(height: 12),
            ],
          ),
    );
    if (choice == null || !mounted) return;
    switch (choice) {
      case 'edit':
        context.push('/social-journal');
      case 'report':
        await reportContent(context, 'journal_entry', post.entry.id);
      case 'block':
        if (await blockPerson(context, post.author)) {
          widget.onRemoved(author: post.author.id);
        }
      case 'delete':
        final sure = await confirmSheet(
          context,
          title: context.say('Delete this post?', 'حذف هذا المنشور؟'),
          detail: context.say(
            'It also leaves your travel journal and cannot be brought back.',
            'سيُحذف أيضًا من مذكراتك ولا يمكن استرجاعه.',
          ),
          action: context.say('Delete', 'حذف'),
        );
        if (!sure) return;
        try {
          await JournalRepository.instance.delete(post.entry);
          widget.onRemoved();
        } catch (e) {
          if (mounted) socialFailure(context, e);
        }
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final colors = Theme.of(context).colorScheme;
    final tone = HeritageTone.of(context);
    final e = post.entry;
    final caption = postCaption(e);
    final place = postPlace(e, ar);
    final long = caption.characters.length > 160;
    return Padding(
      padding: const EdgeInsets.only(bottom: 18),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsetsDirectional.fromSTEB(14, 6, 4, 8),
            child: Row(
              children: [
                Expanded(
                  child: InkWell(
                    borderRadius: BorderRadius.circular(24),
                    onTap: () => openProfile(context, post.author.id),
                    child: Row(
                      children: [
                        SocialAvatar(post.author, radius: 19),
                        const SizedBox(width: 10),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                post.author.name,
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: const TextStyle(
                                  fontWeight: FontWeight.w700,
                                ),
                              ),
                              if (place != null)
                                Text(
                                  place,
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                  style: Theme.of(context).textTheme.bodySmall,
                                ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
                IconButton(
                  tooltip: ar ? 'خيارات' : tr('Options'),
                  onPressed: _menu,
                  icon: const Icon(Icons.more_horiz_rounded),
                ),
              ],
            ),
          ),
          GestureDetector(
            onDoubleTap: () {
              _heart.forward(from: 0);
              _like(true);
            },
            child: Stack(
              alignment: Alignment.center,
              children: [
                if (e.photoPath != null)
                  AspectRatio(
                    aspectRatio: 4 / 5,
                    child: PrivatePhoto(
                      bucket: 'journal-media',
                      path: e.photoPath!,
                    ),
                  )
                else
                  Container(
                    width: double.infinity,
                    constraints: const BoxConstraints(minHeight: 190),
                    alignment: Alignment.center,
                    padding: const EdgeInsets.all(28),
                    decoration: const BoxDecoration(
                      gradient: AppColors.nightGradient,
                    ),
                    child: Text(
                      caption,
                      maxLines: 9,
                      overflow: TextOverflow.ellipsis,
                      textAlign: TextAlign.center,
                      style: Heritage.heading(ar, 22),
                    ),
                  ),
                IgnorePointer(
                  child: FadeTransition(
                    opacity: TweenSequence<double>([
                      TweenSequenceItem(
                        tween: Tween(begin: 0.0, end: .95),
                        weight: 30,
                      ),
                      TweenSequenceItem(tween: ConstantTween(.95), weight: 30),
                      TweenSequenceItem(
                        tween: Tween(begin: .95, end: 0.0),
                        weight: 40,
                      ),
                    ]).animate(_heart),
                    child: const Icon(
                      Icons.favorite_rounded,
                      size: 110,
                      color: Colors.white,
                    ),
                  ),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 4),
            child: Row(
              children: [
                IconButton(
                  key: Key('like_${e.id}'),
                  tooltip: ar ? 'إعجاب' : tr('Like'),
                  onPressed: () => _like(!post.liked),
                  icon: Icon(
                    post.liked
                        ? Icons.favorite_rounded
                        : Icons.favorite_border_rounded,
                    color: post.liked ? const Color(0xFFE5484D) : null,
                  ),
                ),
                IconButton(
                  tooltip: ar ? 'التعليقات' : tr('Comments'),
                  onPressed: _comments,
                  icon: const Icon(Icons.mode_comment_outlined),
                ),
                IconButton(
                  tooltip: ar ? 'إرسال في محادثة' : tr('Send in a chat'),
                  onPressed: _send,
                  icon: const Icon(Icons.send_outlined),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (post.likes > 0)
                  Text(
                    ar
                        ? 'الإعجابات: ${post.likes}'
                        : post.likes == 1
                        ? tr('1 like')
                        : tr('{0} likes', [post.likes]),
                    style: const TextStyle(fontWeight: FontWeight.w700),
                  ),
                if (e.photoPath != null && caption.isNotEmpty) ...[
                  const SizedBox(height: 3),
                  InkWell(
                    onTap: long ? () => setState(() => _open = !_open) : null,
                    child: Text.rich(
                      TextSpan(
                        children: [
                          TextSpan(
                            text: '${post.author.name}  ',
                            style: const TextStyle(fontWeight: FontWeight.w700),
                          ),
                          TextSpan(text: caption),
                        ],
                      ),
                      maxLines: _open ? null : 3,
                      overflow: _open ? null : TextOverflow.ellipsis,
                      style: TextStyle(color: colors.onSurface, height: 1.35),
                    ),
                  ),
                ],
                if (post.comments > 0)
                  Padding(
                    padding: const EdgeInsets.only(top: 4),
                    child: InkWell(
                      onTap: _comments,
                      child: Text(
                        ar
                            ? 'عرض التعليقات (${post.comments})'
                            : post.comments == 1
                            ? tr('View 1 comment')
                            : tr('View all {0} comments', [post.comments]),
                        style: TextStyle(color: tone.muted),
                      ),
                    ),
                  ),
                const SizedBox(height: 4),
                Text(
                  timeAgo(e.createdAt, ar),
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// Returns the number of comments when it closes.
class CommentsSheet extends StatefulWidget {
  const CommentsSheet({super.key, required this.post});
  final SocialPost post;
  @override
  State<CommentsSheet> createState() => _CommentsSheetState();
}

class _CommentsSheetState extends State<CommentsSheet> {
  final _input = TextEditingController();
  List<SocialComment>? _comments;
  Object? _error;
  bool _sending = false;
  SocialRepository get _repo => SocialRepository.instance;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _input.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final all = await _repo.comments(widget.post.entry.id);
      if (mounted) {
        setState(() {
          _comments = all;
          _error = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Future<void> _send() async {
    final body = _input.text.trim();
    if (body.isEmpty || _sending) return;
    setState(() => _sending = true);
    try {
      await _repo.comment(widget.post.entry.id, body);
      _input.clear();
      await _load();
    } catch (e) {
      if (mounted) socialFailure(context, e);
    } finally {
      if (mounted) setState(() => _sending = false);
    }
  }

  Future<void> _delete(SocialComment c) async {
    try {
      await _repo.deleteComment(c.id);
      await _load();
    } catch (e) {
      if (mounted) socialFailure(context, e);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final me = _repo.myId;
    final comments = _comments;
    return PopScope<int>(
      canPop: false,
      onPopInvokedWithResult: (done, _) {
        if (!done) Navigator.pop(context, _comments?.length);
      },
      child: Padding(
        padding: EdgeInsets.only(
          bottom: MediaQuery.viewInsetsOf(context).bottom,
        ),
        child: SizedBox(
          height: MediaQuery.sizeOf(context).height * .66,
          child: Column(
            children: [
              Text(
                ar ? 'التعليقات' : tr('Comments'),
                style: Theme.of(context).textTheme.titleLarge,
              ),
              Expanded(
                child:
                    _error != null && comments == null
                        ? SingleChildScrollView(
                          child: SocialRetry(error: _error!, onRetry: _load),
                        )
                        : comments == null
                        ? const Center(child: CircularProgressIndicator())
                        : comments.isEmpty
                        ? SingleChildScrollView(
                          child: SocialEmpty(
                            icon: Icons.mode_comment_outlined,
                            title:
                                ar ? 'لا تعليقات بعد' : tr('No comments yet'),
                            detail:
                                ar
                                    ? 'ابدأ الحوار.'
                                    : tr('Start the conversation.'),
                          ),
                        )
                        : ListView.builder(
                          padding: const EdgeInsets.symmetric(vertical: 8),
                          itemCount: comments.length,
                          itemBuilder: (context, i) {
                            final c = comments[i];
                            final canDelete =
                                c.author.id == me ||
                                widget.post.author.id == me;
                            return ListTile(
                              leading: InkWell(
                                onTap: () => openProfile(context, c.author.id),
                                child: SocialAvatar(c.author, radius: 18),
                              ),
                              title: Text.rich(
                                TextSpan(
                                  children: [
                                    TextSpan(
                                      text: '${c.author.name}  ',
                                      style: const TextStyle(
                                        fontWeight: FontWeight.w700,
                                      ),
                                    ),
                                    TextSpan(text: c.body),
                                  ],
                                ),
                                style: const TextStyle(fontSize: 14),
                              ),
                              subtitle: Text(timeAgo(c.createdAt, ar)),
                              trailing: PopupMenuButton<String>(
                                tooltip: ar ? 'خيارات' : tr('Options'),
                                onSelected:
                                    (v) =>
                                        v == 'delete'
                                            ? _delete(c)
                                            : reportContent(
                                              context,
                                              'journal_comment',
                                              c.id,
                                            ),
                                itemBuilder:
                                    (_) => [
                                      if (canDelete)
                                        PopupMenuItem(
                                          value: 'delete',
                                          child: Text(
                                            ar ? 'حذف' : tr('Delete'),
                                          ),
                                        ),
                                      if (c.author.id != me)
                                        PopupMenuItem(
                                          value: 'report',
                                          child: Text(
                                            ar ? 'إبلاغ' : tr('Report'),
                                          ),
                                        ),
                                    ],
                              ),
                            );
                          },
                        ),
              ),
              SafeArea(
                top: false,
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(12, 4, 12, 10),
                  child: Row(
                    children: [
                      Expanded(
                        child: TextField(
                          controller: _input,
                          maxLength: 280,
                          minLines: 1,
                          maxLines: 4,
                          decoration: InputDecoration(
                            hintText: ar ? 'اكتب تعليقًا' : tr('Add a comment'),
                            counterText: '',
                          ),
                        ),
                      ),
                      const SizedBox(width: 8),
                      IconButton.filled(
                        tooltip: ar ? 'نشر' : tr('Post'),
                        onPressed: _sending ? null : _send,
                        icon: Icon(
                          Icons.arrow_upward_rounded,
                          color: Theme.of(context).colorScheme.onPrimary,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

/// A single post, from a profile grid, a chat or the activity list.
class PostScreen extends StatefulWidget {
  const PostScreen({super.key, required this.postId});
  final String postId;
  @override
  State<PostScreen> createState() => _PostScreenState();
}

class _PostScreenState extends State<PostScreen> {
  SocialPost? _post;
  Object? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final post = await SocialRepository.instance.post(widget.postId);
      if (mounted) setState(() => _post = post);
    } catch (e) {
      if (mounted) setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context, to: '/portal-community'),
        title: Text(ar ? 'منشور' : tr('Post')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 560),
          child:
              _loading
                  ? const Center(child: CircularProgressIndicator())
                  : ListView(
                    children: [
                      if (_error != null)
                        SocialRetry(error: _error!, onRetry: _load)
                      else if (_post == null)
                        SocialEmpty(
                          icon: Icons.hide_image_outlined,
                          title:
                              ar
                                  ? 'هذا المنشور غير متاح'
                                  : tr('This post is not available'),
                          detail:
                              ar
                                  ? 'ربما حُذف أو أصبح خاصًا.'
                                  : tr(
                                    'It may have been deleted or made private.',
                                  ),
                        )
                      else
                        PostCard(
                          post: _post!,
                          onChanged: (p) => setState(() => _post = p),
                          onRemoved: ({author}) {
                            if (context.canPop()) {
                              context.pop();
                            } else {
                              context.go('/portal-community');
                            }
                          },
                        ),
                    ],
                  ),
        ),
      ),
    );
  }
}
