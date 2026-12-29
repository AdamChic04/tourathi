import 'dart:async';

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/words.dart';
import '../community/travel_groups.dart';
import 'photo_source.dart';
import 'social_repository.dart';
import 'social_widgets.dart';

/// Private chats and travel groups in one place.
class InboxScreen extends StatefulWidget {
  const InboxScreen({super.key});
  @override
  State<InboxScreen> createState() => _InboxScreenState();
}

class _InboxScreenState extends State<InboxScreen> {
  List<InboxThread>? _threads;
  Object? _error;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _load();
    _timer = Timer.periodic(const Duration(seconds: 12), (_) => _load());
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final all = await SocialRepository.instance.inbox();
      if (mounted) {
        setState(() {
          _threads = all;
          _error = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Future<void> _new() async {
    final who = await context.push<SocialProfile>('/people?pick=1');
    if (who != null && mounted) await _open(who.id);
  }

  Future<void> _open(String id) async {
    await context.push('/chat/$id');
    await _load();
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return DefaultTabController(
      length: 2,
      child: Scaffold(
        appBar: AppBar(
          leading: appBackLeading(context, to: '/portal-community'),
          title: Text(ar ? 'المحادثات' : tr('Messages')),
          actions: [
            IconButton(
              key: const Key('new_chat'),
              tooltip: ar ? 'رسالة جديدة' : tr('New message'),
              onPressed: _new,
              icon: const Icon(Icons.edit_square),
            ),
          ],
          bottom: TabBar(
            tabs: [
              Tab(text: ar ? 'الأشخاص' : tr('People')),
              Tab(text: ar ? 'مجموعات السفر' : tr('Travel groups')),
            ],
          ),
        ),
        body: TabBarView(children: [_people(ar), const TravelGroupList()]),
      ),
    );
  }

  Widget _people(bool ar) {
    final threads = _threads;
    if (threads == null && _error == null) {
      return const Center(child: CircularProgressIndicator());
    }
    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        physics: const AlwaysScrollableScrollPhysics(),
        children: [
          // A failed refresh must not hide chats already on the screen.
          if (threads == null)
            SocialRetry(error: _error!, onRetry: _load)
          else if (threads.isEmpty)
            SocialEmpty(
              icon: Icons.send_outlined,
              title: ar ? 'لا رسائل بعد' : tr('No messages yet'),
              detail:
                  ar
                      ? 'راسل مسافرًا أو أحد الطهاة المحليين.'
                      : tr('Write to a traveler or a local cook.'),
              action: FilledButton(
                onPressed: _new,
                child: Text(ar ? 'رسالة جديدة' : tr('New message')),
              ),
            )
          else
            for (final t in threads)
              ListTile(
                key: ValueKey(t.id),
                leading: SocialAvatar(t.other, radius: 26),
                title: Text(
                  t.other.name,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    fontWeight:
                        t.unread > 0 ? FontWeight.w800 : FontWeight.w600,
                  ),
                ),
                subtitle: Text(
                  [
                    if (t.mine) ar ? 'أنت:' : tr('You:'),
                    switch (t.kind) {
                      'photo' => ar ? 'صورة' : tr('Photo'),
                      'post' => ar ? 'منشور' : tr('Post'),
                      _ => t.preview,
                    },
                  ].join(' '),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    fontWeight: t.unread > 0 ? FontWeight.w700 : null,
                  ),
                ),
                trailing: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  crossAxisAlignment: CrossAxisAlignment.end,
                  children: [
                    Text(
                      timeAgo(t.at, ar),
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                    if (t.unread > 0) ...[
                      const SizedBox(height: 4),
                      Badge(label: Text('${t.unread}')),
                    ],
                  ],
                ),
                onTap: () => _open(t.other.id),
              ),
        ],
      ),
    );
  }
}

/// One private chat with [otherId].
class DirectChatScreen extends StatefulWidget {
  const DirectChatScreen({super.key, required this.otherId});
  final String otherId;
  @override
  State<DirectChatScreen> createState() => _DirectChatScreenState();
}

class _DirectChatScreenState extends State<DirectChatScreen> {
  final _input = TextEditingController();
  SocialProfile? _other;
  String? _thread;
  List<DirectMessage> _messages = [];
  Object? _error;
  bool _loading = true, _sending = false, _polling = false;
  Timer? _timer;
  SocialRepository get _repo => SocialRepository.instance;

  @override
  void initState() {
    super.initState();
    _start();
  }

  @override
  void dispose() {
    _timer?.cancel();
    _input.dispose();
    super.dispose();
  }

  Future<void> _start() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final other = await _repo.profile(widget.otherId);
      final thread = await _repo.threadWith(widget.otherId);
      if (!mounted) return;
      setState(() {
        _other = other;
        _thread = thread;
      });
      await _refresh();
      _timer ??= Timer.periodic(const Duration(seconds: 3), (_) => _refresh());
    } catch (e) {
      if (mounted) setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _refresh() async {
    if (_polling) return;
    _polling = true;
    try {
      _thread ??= await _repo.threadWith(widget.otherId);
      final thread = _thread;
      if (thread == null) return;
      final all = await _repo.messages(thread);
      if (!mounted) return;
      setState(() => _messages = all);
      if (all.any((m) => m.senderId != _repo.myId && m.readAt == null)) {
        await _repo.markRead(thread);
      }
    } catch (_) {
      // What is on the screen stays; the next round tries again.
    } finally {
      _polling = false;
    }
  }

  Future<void> _send({PickedPhoto? photo}) async {
    final body = photo == null ? _input.text.trim() : '';
    if (_sending || (body.isEmpty && photo == null)) return;
    setState(() => _sending = true);
    try {
      _thread = await _repo.send(widget.otherId, body: body, photo: photo);
      if (photo == null) _input.clear();
      final all = await _repo.messages(_thread!);
      if (mounted) setState(() => _messages = all);
    } catch (e) {
      if (mounted) socialFailure(context, e);
    } finally {
      if (mounted) setState(() => _sending = false);
    }
  }

  Future<void> _photo() async {
    final photo = await choosePhoto(context);
    if (photo != null && mounted) await _send(photo: photo);
  }

  Future<void> _hold(DirectMessage m) async {
    final mine = m.senderId == _repo.myId;
    final choice = await showModalBottomSheet<bool>(
      context: context,
      showDragHandle: true,
      useSafeArea: true,
      builder:
          (s) => ListTile(
            leading: Icon(mine ? Icons.undo_rounded : Icons.flag_outlined),
            title: Text(
              mine
                  ? context.say('Unsend message', 'التراجع عن الرسالة')
                  : context.say('Report message', 'الإبلاغ عن الرسالة'),
            ),
            subtitle: Text(
              mine
                  ? context.say(
                    'Removes it for both of you',
                    'تُحذف لديكما معًا',
                  )
                  : context.say(
                    'The team sees that you reported it',
                    'سيصل البلاغ إلى الفريق',
                  ),
            ),
            onTap: () => Navigator.pop(s, true),
          ),
    );
    if (choice != true || !mounted) return;
    if (!mine) {
      await reportContent(context, 'direct_message', m.id);
      return;
    }
    try {
      await _repo.unsend(m);
      await _refresh();
    } catch (e) {
      if (mounted) socialFailure(context, e);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final other = _other;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context, to: '/portal-chats'),
        titleSpacing: 0,
        title:
            other == null
                ? null
                : InkWell(
                  onTap: () => openProfile(context, other.id),
                  child: Row(
                    children: [
                      SocialAvatar(other, radius: 18),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          other.name,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                    ],
                  ),
                ),
        actions: [
          if (other != null)
            PopupMenuButton<String>(
              tooltip: ar ? 'خيارات' : tr('Options'),
              onSelected: (v) async {
                if (v == 'report') {
                  await reportContent(context, 'profile', other.id);
                } else if (await blockPerson(context, other) &&
                    context.mounted) {
                  Navigator.of(context).maybePop();
                }
              },
              itemBuilder:
                  (_) => [
                    PopupMenuItem(
                      value: 'block',
                      child: Text(ar ? 'حظر' : tr('Block')),
                    ),
                    PopupMenuItem(
                      value: 'report',
                      child: Text(ar ? 'إبلاغ' : tr('Report')),
                    ),
                  ],
            ),
        ],
      ),
      body:
          _loading
              ? const Center(child: CircularProgressIndicator())
              : _error != null
              ? SingleChildScrollView(
                child: SocialRetry(error: _error!, onRetry: _start),
              )
              : other == null
              ? SocialEmpty(
                icon: Icons.person_off_outlined,
                title:
                    ar
                        ? 'هذا الشخص غير متاح'
                        : tr('This person is not available'),
              )
              : Center(
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 680),
                  child: Column(
                    children: [
                      Expanded(
                        child:
                            _messages.isEmpty
                                ? SingleChildScrollView(
                                  child: SocialEmpty(
                                    icon: Icons.waving_hand_outlined,
                                    title:
                                        ar
                                            ? 'قل مرحبًا لـ ${other.name}'
                                            : tr('Say hello to {0}', [
                                              other.name,
                                            ]),
                                  ),
                                )
                                : ListView.builder(
                                  reverse: true,
                                  padding: const EdgeInsets.all(14),
                                  itemCount: _messages.length,
                                  itemBuilder: (_, i) => _bubble(i, ar),
                                ),
                      ),
                      MessageInput(
                        controller: _input,
                        busy: _sending,
                        onSend: _send,
                        onPhoto: _photo,
                      ),
                    ],
                  ),
                ),
              ),
    );
  }

  Widget _bubble(int i, bool ar) {
    final m = _messages[i];
    final mine = m.senderId == _repo.myId;
    final colors = Theme.of(context).colorScheme;
    return Align(
      alignment:
          mine
              ? AlignmentDirectional.centerEnd
              : AlignmentDirectional.centerStart,
      child: Column(
        crossAxisAlignment:
            mine ? CrossAxisAlignment.end : CrossAxisAlignment.start,
        children: [
          GestureDetector(
            onLongPress: () => _hold(m),
            child: Container(
              constraints: BoxConstraints(
                maxWidth: MediaQuery.sizeOf(context).width.clamp(0, 680) * .76,
              ),
              margin: const EdgeInsets.only(bottom: 6),
              clipBehavior: Clip.antiAlias,
              decoration: BoxDecoration(
                color:
                    mine
                        ? const Color(0xFF2C5D4B)
                        : colors.surfaceContainerHighest,
                borderRadius: BorderRadius.circular(20),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (m.photoPath != null)
                    InkWell(
                      onTap:
                          () => showDialog<void>(
                            context: context,
                            builder:
                                (_) => Dialog.fullscreen(
                                  backgroundColor: Colors.black,
                                  child: SafeArea(
                                    child: Stack(
                                      children: [
                                        Positioned.fill(
                                          child: InteractiveViewer(
                                            child: PrivatePhoto(
                                              bucket: 'chat-media',
                                              path: m.photoPath!,
                                              fit: BoxFit.contain,
                                            ),
                                          ),
                                        ),
                                        const PositionedDirectional(
                                          top: 6,
                                          end: 6,
                                          child: CloseButton(
                                            color: Colors.white,
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                ),
                          ),
                      child: SizedBox(
                        width: 230,
                        height: 270,
                        child: PrivatePhoto(
                          bucket: 'chat-media',
                          path: m.photoPath!,
                        ),
                      ),
                    ),
                  if (m.entryId != null)
                    ListTile(
                      dense: true,
                      leading: Icon(
                        Icons.photo_outlined,
                        color: HeritageTone.of(context).accent,
                      ),
                      title: Text(
                        ar ? 'منشور من المجتمع' : tr('A shared post'),
                      ),
                      subtitle: Text(ar ? 'اضغط للفتح' : tr('Tap to open')),
                      onTap: () => context.push('/post/${m.entryId}'),
                    ),
                  if (m.body.isNotEmpty)
                    Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 15,
                        vertical: 10,
                      ),
                      child: Text(
                        m.body,
                        style: TextStyle(
                          color: mine ? Colors.white : colors.onSurface,
                          height: 1.35,
                        ),
                      ),
                    )
                  else if (m.photoPath == null && m.entryId == null)
                    Padding(
                      padding: const EdgeInsets.all(12),
                      child: Text(
                        ar
                            ? 'هذا المنشور لم يعد متاحًا'
                            : tr('This post is no longer available'),
                      ),
                    ),
                ],
              ),
            ),
          ),
          if (i == 0)
            Padding(
              padding: const EdgeInsets.only(bottom: 4),
              child: Text(
                mine && m.readAt != null
                    ? (ar ? 'شوهدت' : tr('Seen'))
                    : timeAgo(m.createdAt, ar),
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ),
        ],
      ),
    );
  }
}

/// The line at the bottom of every chat.
class MessageInput extends StatelessWidget {
  const MessageInput({
    super.key,
    required this.controller,
    required this.busy,
    required this.onSend,
    this.onPhoto,
  });
  final TextEditingController controller;
  final bool busy;
  final VoidCallback onSend;
  final VoidCallback? onPhoto;

  @override
  Widget build(BuildContext context) => SafeArea(
    top: false,
    child: Padding(
      padding: const EdgeInsets.fromLTRB(8, 6, 10, 10),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.end,
        children: [
          if (onPhoto != null)
            IconButton(
              tooltip: context.say('Send a photo', 'إرسال صورة'),
              onPressed: busy ? null : onPhoto,
              icon: const Icon(Icons.add_photo_alternate_outlined),
            ),
          Expanded(
            child: TextField(
              controller: controller,
              maxLength: 2000,
              minLines: 1,
              maxLines: 5,
              decoration: InputDecoration(
                counterText: '',
                hintText: context.say('Write a message', 'اكتب رسالة'),
              ),
            ),
          ),
          const SizedBox(width: 8),
          IconButton.filled(
            key: const Key('send_message'),
            tooltip: context.say('Send', 'إرسال'),
            onPressed: busy ? null : onSend,
            icon: Icon(
              Icons.send_rounded,
              color: Theme.of(context).colorScheme.onPrimary,
            ),
          ),
        ],
      ),
    ),
  );
}
