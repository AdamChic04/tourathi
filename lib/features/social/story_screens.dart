import 'dart:async';

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/words.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import 'photo_source.dart';
import 'place_field.dart';
import 'social_repository.dart';
import 'social_widgets.dart';

String storyPlace(String saved, bool ar) {
  final place =
      JordanPlaceSeed.places.where((p) => p.name == saved).firstOrNull;
  return place == null ? saved : (ar ? place.nameAr : place.name);
}

class StoryComposer extends StatefulWidget {
  const StoryComposer({super.key});
  @override
  State<StoryComposer> createState() => _StoryComposerState();
}

class _StoryComposerState extends State<StoryComposer> {
  final _text = TextEditingController();
  PickedPhoto? _photo;
  Place? _place;
  bool _sending = false;

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  Future<void> _pick() async {
    final photo = await choosePhoto(context);
    if (photo != null && mounted) setState(() => _photo = photo);
  }

  Future<void> _share() async {
    setState(() => _sending = true);
    try {
      await SocialRepository.instance.addStory(
        photo: _photo,
        body: _text.text.trim(),
        place: _place?.name ?? '',
      );
      if (mounted) Navigator.pop(context, true);
    } catch (e) {
      if (mounted) {
        setState(() => _sending = false);
        socialFailure(context, e);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final ready = _photo != null || _text.text.trim().isNotEmpty;
    return Scaffold(
      appBar: AppBar(title: Text(ar ? 'قصة جديدة' : tr('New story'))),
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 520),
            child: ListView(
              padding: const EdgeInsets.all(16),
              children: [
                if (_sending) const LinearProgressIndicator(),
                AspectRatio(
                  aspectRatio: 3 / 4,
                  child: ClipRRect(
                    borderRadius: BorderRadius.circular(24),
                    child: InkWell(
                      onTap: _sending ? null : _pick,
                      child: Stack(
                        fit: StackFit.expand,
                        children: [
                          const DecoratedBox(
                            decoration: BoxDecoration(
                              gradient: AppColors.desertGradient,
                            ),
                          ),
                          if (_photo != null)
                            Image.memory(_photo!.bytes, fit: BoxFit.cover),
                          if (_photo == null && _text.text.trim().isEmpty)
                            Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                const Icon(
                                  Icons.add_a_photo_outlined,
                                  size: 48,
                                  color: Colors.white,
                                ),
                                const SizedBox(height: 10),
                                Text(
                                  ar ? 'أضف صورة' : tr('Add a photo'),
                                  style: Heritage.heading(ar, 22),
                                ),
                                Text(
                                  ar
                                      ? 'أو اكتب نصًا فقط'
                                      : tr('or just write something below'),
                                  style: Heritage.body,
                                ),
                              ],
                            )
                          else
                            _StoryText(
                              text: _text.text.trim(),
                              ar: ar,
                              onPhoto: _photo != null,
                            ),
                        ],
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: 14),
                TextField(
                  controller: _text,
                  enabled: !_sending,
                  maxLength: 300,
                  minLines: 1,
                  maxLines: 4,
                  onChanged: (_) => setState(() {}),
                  decoration: InputDecoration(
                    hintText: ar ? 'أضف نصًا…' : tr('Add text…'),
                  ),
                ),
                PlaceField(
                  place: _place,
                  onChanged: (p) => setState(() => _place = p),
                ),
                const SizedBox(height: 10),
                FilledButton.icon(
                  key: const Key('share_story'),
                  onPressed: _sending || !ready ? null : _share,
                  icon: const Icon(Icons.send_rounded),
                  label: Text(ar ? 'مشاركة القصة' : tr('Share story')),
                ),
                const SizedBox(height: 8),
                Text(
                  ar
                      ? 'يراها كل من لديه حساب لمدة ٢٤ ساعة، ثم تختفي.'
                      : tr(
                        'Everyone with an account can see it for 24 hours, then it disappears.',
                      ),
                  textAlign: TextAlign.center,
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

class _StoryText extends StatelessWidget {
  const _StoryText({
    required this.text,
    required this.ar,
    required this.onPhoto,
  });
  final String text;
  final bool ar, onPhoto;

  @override
  Widget build(BuildContext context) =>
      text.isEmpty
          ? const SizedBox.shrink()
          : Align(
            alignment:
                onPhoto ? const Alignment(0, .62) : const Alignment(0, -.05),
            child: Container(
              margin: const EdgeInsets.symmetric(horizontal: 22),
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
              decoration:
                  onPhoto
                      ? BoxDecoration(
                        color: const Color(0xB3000000),
                        borderRadius: BorderRadius.circular(14),
                      )
                      : null,
              child: Text(
                text,
                textAlign: TextAlign.center,
                maxLines: 10,
                overflow: TextOverflow.ellipsis,
                style:
                    onPhoto
                        ? const TextStyle(
                          color: Colors.white,
                          fontSize: 17,
                          height: 1.35,
                          fontWeight: FontWeight.w600,
                        )
                        : Heritage.heading(ar, text.length > 120 ? 22 : 28),
              ),
            ),
          );
}

/// Full screen: tap to go on, hold to pause, write to reply.
class StoryViewer extends StatefulWidget {
  const StoryViewer({super.key, required this.groups, required this.start});
  final List<StoryGroup> groups;
  final int start;
  @override
  State<StoryViewer> createState() => _StoryViewerState();
}

class _StoryViewerState extends State<StoryViewer>
    with SingleTickerProviderStateMixin {
  late final AnimationController _clock = AnimationController(
    vsync: this,
    duration: const Duration(seconds: 6),
  )..addStatusListener((s) {
    if (s == AnimationStatus.completed) _next();
  });
  final _reply = TextEditingController();
  final _replyFocus = FocusNode();
  late int _group = widget.start;
  int _item = 0;
  SocialRepository get _repo => SocialRepository.instance;
  StoryGroup get group => widget.groups[_group];
  StoryItem get story => group.items[_item];
  bool get _mine => story.userId == _repo.myId;

  @override
  void initState() {
    super.initState();
    _replyFocus.addListener(() {
      _replyFocus.hasFocus ? _clock.stop() : _clock.forward();
    });
    _open(_firstUnseen(_group));
  }

  @override
  void dispose() {
    _clock.dispose();
    _reply.dispose();
    _replyFocus.dispose();
    super.dispose();
  }

  int _firstUnseen(int g) {
    final i = widget.groups[g].items.indexWhere((s) => !s.seen);
    return i < 0 ? 0 : i;
  }

  void _open(int item) {
    _item = item;
    _clock.forward(from: 0);
    unawaited(_repo.markSeen(story));
  }

  void _next() {
    if (!mounted) return;
    setState(() {
      if (_item + 1 < group.items.length) {
        _open(_item + 1);
      } else if (_group + 1 < widget.groups.length) {
        _group++;
        _open(_firstUnseen(_group));
      } else {
        Navigator.pop(context);
      }
    });
  }

  void _back() => setState(() {
    if (_item > 0) {
      _open(_item - 1);
    } else if (_group > 0) {
      _group--;
      _open(widget.groups[_group].items.length - 1);
    } else {
      _open(0);
    }
  });

  /// Pauses while [action] is on the screen.
  Future<void> _paused(Future<void> Function() action) async {
    _clock.stop();
    await action();
    if (mounted && !_replyFocus.hasFocus) _clock.forward();
  }

  Future<void> _send() async {
    final text = _reply.text.trim();
    if (text.isEmpty) return;
    final other = group.author;
    _reply.clear();
    _replyFocus.unfocus();
    try {
      await _repo.send(
        other.id,
        body: context.say(
          tr('Replied to your story: {0}', [text]),
          'رد على قصتك: $text',
        ),
      );
      if (mounted) showNotice(context, 'Sent.', 'تم الإرسال.');
    } catch (e) {
      if (mounted) socialFailure(context, e);
    }
  }

  Future<void> _menu() => _paused(() async {
    final choice = await showModalBottomSheet<String>(
      context: context,
      showDragHandle: true,
      useSafeArea: true,
      builder:
          (s) => Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              if (_mine)
                ListTile(
                  leading: const Icon(Icons.delete_outline),
                  title: Text(context.say('Delete story', 'حذف القصة')),
                  onTap: () => Navigator.pop(s, 'delete'),
                )
              else ...[
                ListTile(
                  leading: const Icon(Icons.flag_outlined),
                  title: Text(context.say('Report story', 'الإبلاغ عن القصة')),
                  onTap: () => Navigator.pop(s, 'report'),
                ),
                ListTile(
                  leading: const Icon(Icons.block_rounded),
                  title: Text(
                    context.say(
                      tr('Block {0}', [group.author.name]),
                      'حظر ${group.author.name}',
                    ),
                  ),
                  onTap: () => Navigator.pop(s, 'block'),
                ),
              ],
              const SizedBox(height: 12),
            ],
          ),
    );
    if (choice == null || !mounted) return;
    if (choice == 'report') {
      await reportContent(context, 'community_story', story.id);
    } else if (choice == 'block') {
      if (await blockPerson(context, group.author) && mounted) {
        Navigator.pop(context);
      }
    } else {
      try {
        await _repo.deleteStory(story);
        if (mounted) Navigator.pop(context);
      } catch (e) {
        if (mounted) socialFailure(context, e);
      }
    }
  });

  Future<void> _viewers() => _paused(
    () => showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      useSafeArea: true,
      isScrollControlled: true,
      builder:
          (s) => SizedBox(
            height: MediaQuery.sizeOf(context).height * .5,
            child: FutureBuilder<List<SocialProfile>>(
              future: _repo.viewers(story.id),
              builder: (context, snap) {
                if (snap.hasError) {
                  return SocialRetry(
                    error: snap.error!,
                    onRetry: () => Navigator.pop(s),
                  );
                }
                if (!snap.hasData) {
                  return const Center(child: CircularProgressIndicator());
                }
                final people = snap.data!;
                return ListView(
                  children: [
                    Padding(
                      padding: const EdgeInsets.all(12),
                      child: Text(
                        context.say(
                          people.isEmpty
                              ? tr('No views yet')
                              : tr('Seen by {0}', [people.length]),
                          people.isEmpty
                              ? 'لا مشاهدات بعد'
                              : 'شاهدها ${people.length}',
                        ),
                        textAlign: TextAlign.center,
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                    ),
                    for (final p in people) PersonTile(p),
                  ],
                );
              },
            ),
          ),
    ),
  );

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final width = MediaQuery.sizeOf(context).width;
    final place = storyPlace(story.destination, ar);
    return Scaffold(
      backgroundColor: Colors.black,
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: Column(
              children: [
                Expanded(
                  child: GestureDetector(
                    behavior: HitTestBehavior.opaque,
                    onTapUp: (d) {
                      if (_replyFocus.hasFocus) {
                        _replyFocus.unfocus();
                        return;
                      }
                      final start = d.globalPosition.dx < width * .3;
                      // In Arabic the next story is on the left.
                      (Directionality.of(context) == TextDirection.rtl
                              ? d.globalPosition.dx > width * .7
                              : start)
                          ? _back()
                          : _next();
                    },
                    onLongPressStart: (_) => _clock.stop(),
                    onLongPressEnd: (_) => _clock.forward(),
                    child: Stack(
                      fit: StackFit.expand,
                      children: [
                        if (story.photoPath != null)
                          PrivatePhoto(
                            key: ValueKey(story.id),
                            bucket: 'story-media',
                            path: story.photoPath!,
                            fit: BoxFit.contain,
                          )
                        else
                          const DecoratedBox(
                            decoration: BoxDecoration(
                              gradient: AppColors.desertGradient,
                            ),
                          ),
                        const DecoratedBox(
                          decoration: BoxDecoration(
                            gradient: LinearGradient(
                              begin: Alignment.topCenter,
                              end: Alignment(0, -.55),
                              colors: [Color(0xA6000000), Color(0x00000000)],
                            ),
                          ),
                        ),
                        _StoryText(
                          text: story.body.trim(),
                          ar: ar,
                          onPhoto: story.photoPath != null,
                        ),
                        Padding(
                          padding: const EdgeInsets.fromLTRB(10, 8, 4, 0),
                          child: Column(
                            children: [
                              Row(
                                children: [
                                  for (var i = 0; i < group.items.length; i++)
                                    Expanded(
                                      child: Padding(
                                        padding: const EdgeInsets.symmetric(
                                          horizontal: 2,
                                        ),
                                        child: AnimatedBuilder(
                                          animation: _clock,
                                          builder:
                                              (_, __) =>
                                                  LinearProgressIndicator(
                                                    minHeight: 3,
                                                    value:
                                                        i < _item
                                                            ? 1
                                                            : i > _item
                                                            ? 0
                                                            : _clock.value,
                                                    color: Colors.white,
                                                    backgroundColor:
                                                        Colors.white30,
                                                  ),
                                        ),
                                      ),
                                    ),
                                ],
                              ),
                              const SizedBox(height: 8),
                              Row(
                                children: [
                                  SocialAvatar(group.author, radius: 18),
                                  const SizedBox(width: 10),
                                  Expanded(
                                    child: Column(
                                      crossAxisAlignment:
                                          CrossAxisAlignment.start,
                                      children: [
                                        Text(
                                          group.author.name,
                                          maxLines: 1,
                                          overflow: TextOverflow.ellipsis,
                                          style: const TextStyle(
                                            color: Colors.white,
                                            fontWeight: FontWeight.w700,
                                          ),
                                        ),
                                        Text(
                                          [
                                            timeAgo(story.createdAt, ar),
                                            if (place.isNotEmpty) place,
                                          ].join(' · '),
                                          maxLines: 1,
                                          overflow: TextOverflow.ellipsis,
                                          style: const TextStyle(
                                            color: Colors.white,
                                            fontSize: 12,
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                  IconButton(
                                    tooltip: ar ? 'خيارات' : tr('Options'),
                                    onPressed: _menu,
                                    icon: const Icon(
                                      Icons.more_horiz_rounded,
                                      color: Colors.white,
                                    ),
                                  ),
                                  IconButton(
                                    tooltip: ar ? 'إغلاق' : tr('Close'),
                                    onPressed: () => Navigator.pop(context),
                                    icon: const Icon(
                                      Icons.close_rounded,
                                      color: Colors.white,
                                    ),
                                  ),
                                ],
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.fromLTRB(14, 8, 8, 10),
                  child:
                      _mine
                          ? TextButton.icon(
                            onPressed: _viewers,
                            style: TextButton.styleFrom(
                              foregroundColor: Colors.white,
                            ),
                            icon: const Icon(Icons.visibility_outlined),
                            label: Text(ar ? 'من شاهدها' : tr('Who watched')),
                          )
                          : Row(
                            children: [
                              Expanded(
                                child: TextField(
                                  controller: _reply,
                                  focusNode: _replyFocus,
                                  maxLength: 500,
                                  style: const TextStyle(color: Colors.white),
                                  onSubmitted: (_) => _send(),
                                  decoration: InputDecoration(
                                    counterText: '',
                                    filled: true,
                                    fillColor: const Color(0xFF1E1E1E),
                                    hintText:
                                        ar
                                            ? 'الرد على ${group.author.name}…'
                                            : tr('Reply to {0}…', [
                                              group.author.name,
                                            ]),
                                    hintStyle: const TextStyle(
                                      color: Color(0xFFBDBDBD),
                                    ),
                                  ),
                                ),
                              ),
                              IconButton(
                                tooltip: ar ? 'إرسال' : tr('Send'),
                                onPressed: _send,
                                icon: const Icon(
                                  Icons.send_rounded,
                                  color: Colors.white,
                                ),
                              ),
                            ],
                          ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
