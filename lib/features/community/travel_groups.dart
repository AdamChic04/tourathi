import 'dart:async';

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../social/chat_screens.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';

const _destinations = <String, String>{
  'Petra': 'assets/images/places/maan-petra.webp',
  'Wadi Rum': 'assets/images/places/maan-wadi-rum.webp',
  'Jerash': 'assets/images/places/jerash-roman-city.webp',
  'Dead Sea': 'assets/images/places/dead-sea.webp',
};

class _Group {
  const _Group(
    this.id,
    this.name,
    this.nameAr,
    this.description,
    this.descriptionAr,
    this.destination,
  );
  final String id, name, nameAr, description, descriptionAr, destination;
}

const _groups = [
  _Group(
    'petra-night-photographers',
    'Petra Night Photographers',
    'مصورون ليلًا في البتراء',
    'Share night shots and photography tips.',
    'شارك الصور الليلية ونصائح التصوير.',
    'Petra',
  ),
  _Group(
    'wadi-rum-hikers',
    'Wadi Rum Hikers',
    'متنزهون في وادي رم',
    'Connect over desert trails and adventures.',
    'تواصل حول مسارات الصحراء والمغامرات.',
    'Wadi Rum',
  ),
  _Group(
    'north-jordan-nature',
    'North Jordan Nature',
    'طبيعة شمال الأردن',
    'Discover nature walks together.',
    'اكتشفوا مسارات الطبيعة معًا.',
    'Jerash',
  ),
];

String _t(bool ar, String en, String arabic) => ar ? arabic : tr(en);

class _DestinationArt extends StatelessWidget {
  const _DestinationArt({required this.destination, required this.ar});
  final String destination;
  final bool ar;

  @override
  Widget build(BuildContext context) {
    final path = _destinations[destination];
    return Stack(
      fit: StackFit.expand,
      children: [
        const DecoratedBox(
          decoration: BoxDecoration(gradient: AppColors.desertGradient),
        ),
        if (path != null)
          Image.asset(
            path,
            fit: BoxFit.cover,
            errorBuilder: (_, __, ___) => const SizedBox.shrink(),
          ),
      ],
    );
  }
}

/// The travel groups that anyone can join.
class TravelGroupList extends StatelessWidget {
  const TravelGroupList({super.key});
  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final colors = Theme.of(context).colorScheme;
    return Center(
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 680),
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Text(
              _t(ar, 'Find your travel group', 'اعثر على مجموعة السفر'),
              style: Theme.of(
                context,
              ).textTheme.headlineMedium?.copyWith(fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 6),
            Text(
              _t(
                ar,
                'Join a group to exchange tips and stories.',
                'انضم لمجموعة لتبادل النصائح والقصص.',
              ),
            ),
            const SizedBox(height: 18),
            for (final group in _groups) ...[
              Material(
                color: colors.surface,
                borderRadius: BorderRadius.circular(22),
                clipBehavior: Clip.antiAlias,
                child: InkWell(
                  onTap: () => context.push('/portal-chats/${group.id}'),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      SizedBox(
                        height: 128,
                        child: _DestinationArt(
                          destination: group.destination,
                          ar: ar,
                        ),
                      ),
                      Padding(
                        padding: const EdgeInsets.all(14),
                        child: Row(
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    _t(ar, group.name, group.nameAr),
                                    style: Theme.of(context)
                                        .textTheme
                                        .titleMedium
                                        ?.copyWith(fontWeight: FontWeight.w800),
                                  ),
                                  const SizedBox(height: 4),
                                  Text(
                                    _t(
                                      ar,
                                      group.description,
                                      group.descriptionAr,
                                    ),
                                    style:
                                        Theme.of(context).textTheme.bodySmall,
                                  ),
                                ],
                              ),
                            ),
                            Icon(
                              Icons.arrow_forward_rounded,
                              color: colors.primary,
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 14),
            ],
          ],
        ),
      ),
    );
  }
}

class PortalGroupChat extends StatefulWidget {
  const PortalGroupChat({super.key, required this.groupId});
  final String groupId;
  @override
  State<PortalGroupChat> createState() => _PortalGroupChatState();
}

class _PortalGroupChatState extends State<PortalGroupChat> {
  final _client = Supabase.instance.client;
  final _input = TextEditingController();
  List<Map<String, dynamic>> _messages = [];
  Map<String, SocialProfile> _people = {};
  bool _joined = false,
      _loading = true,
      _sending = false,
      _failed = false,
      _refreshing = false,
      _reloadQueued = false;
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _load();
    _timer = Timer.periodic(const Duration(seconds: 5), (_) => _load());
  }

  @override
  void dispose() {
    _timer?.cancel();
    _input.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    if (_sending) return;
    if (_refreshing) {
      // A poll is already running and may miss a message just sent.
      _reloadQueued = true;
      return;
    }
    _refreshing = true;
    try {
      final uid = _client.auth.currentUser?.id;
      final member =
          uid == null
              ? null
              : await _client
                  .from('portal_group_members')
                  .select('group_id')
                  .eq('group_id', widget.groupId)
                  .eq('user_id', uid)
                  .maybeSingle();
      final messages =
          member == null
              ? <Map<String, dynamic>>[]
              : await _client
                  .from('portal_group_messages')
                  .select()
                  .eq('group_id', widget.groupId)
                  .order('created_at', ascending: false)
                  .limit(100);
      final ids = {for (final m in messages) m['user_id'] as String};
      final people =
          ids.every(_people.containsKey)
              ? _people
              : await SocialRepository.instance.profiles(ids);
      final blocked = await SocialRepository.instance.blockedIds();
      messages.removeWhere((m) => blocked.contains(m['user_id']));
      if (mounted) {
        setState(() {
          _people = people;
          _joined = member != null;
          _messages = messages;
          _loading = false;
          _failed = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() {
          _loading = false;
          _failed = true;
        });
      }
    } finally {
      _refreshing = false;
      if (_reloadQueued) {
        _reloadQueued = false;
        if (mounted) unawaited(_load());
      }
    }
  }

  void _notice(bool ar) => ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(
      content: Text(
        _t(
          ar,
          'Action failed. Please retry.',
          'تعذر تنفيذ العملية. حاول مجددًا.',
        ),
      ),
    ),
  );

  Future<void> _join(bool ar) async {
    if (_sending) return;
    setState(() => _sending = true);
    try {
      if (_joined) {
        final uid = _client.auth.currentUser?.id;
        if (uid == null) throw StateError('Sign in required');
        await _client
            .from('portal_group_members')
            .delete()
            .eq('group_id', widget.groupId)
            .eq('user_id', uid);
      } else {
        await _client.from('portal_group_members').insert({
          'group_id': widget.groupId,
        });
      }
    } catch (_) {
      if (mounted) _notice(ar);
    } finally {
      if (mounted) {
        setState(() => _sending = false);
        await _load();
      }
    }
  }

  Future<void> _send(bool ar) async {
    final body = _input.text.trim();
    if (body.isEmpty || _sending || !_joined) return;
    setState(() => _sending = true);
    try {
      await _client.from('portal_group_messages').insert({
        'group_id': widget.groupId,
        'body': body,
      });
      if (mounted) _input.clear();
    } catch (_) {
      if (mounted) _notice(ar);
    } finally {
      if (mounted) {
        setState(() => _sending = false);
        await _load();
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final colors = Theme.of(context).colorScheme;
    final group = _groups.where((g) => g.id == widget.groupId).firstOrNull;
    final name =
        group == null
            ? _t(ar, 'Group chat', 'محادثة المجموعة')
            : _t(ar, group.name, group.nameAr);
    return Scaffold(
      appBar: AppBar(
        title: Text(name, overflow: TextOverflow.ellipsis),
        actions: [
          if (_joined)
            TextButton(
              onPressed: _sending ? null : () => _join(ar),
              child: Text(_t(ar, 'Leave', 'مغادرة')),
            ),
        ],
      ),
      body:
          _loading
              ? const Center(child: CircularProgressIndicator())
              // A failed poll must not replace a chat already on screen.
              : _failed && !_joined
              ? Center(
                child: TextButton.icon(
                  onPressed: _load,
                  icon: const Icon(Icons.refresh),
                  label: Text(
                    _t(
                      ar,
                      'Chat unavailable · Retry',
                      'المحادثة غير متاحة · أعد المحاولة',
                    ),
                  ),
                ),
              )
              : !_joined
              ? ListView(
                padding: const EdgeInsets.all(20),
                children: [
                  if (group != null) ...[
                    ClipRRect(
                      borderRadius: BorderRadius.circular(24),
                      child: SizedBox(
                        height: 210,
                        child: _DestinationArt(
                          destination: group.destination,
                          ar: ar,
                        ),
                      ),
                    ),
                    const SizedBox(height: 18),
                    Text(
                      name,
                      style: Theme.of(context).textTheme.headlineSmall
                          ?.copyWith(fontWeight: FontWeight.w800),
                    ),
                    const SizedBox(height: 8),
                    Text(_t(ar, group.description, group.descriptionAr)),
                  ],
                  const SizedBox(height: 20),
                  FilledButton.icon(
                    onPressed: _sending ? null : () => _join(ar),
                    icon: const Icon(Icons.group_add_rounded),
                    label: Text(_t(ar, 'Join this group', 'انضم للمجموعة')),
                  ),
                ],
              )
              : Column(
                children: [
                  if (group != null)
                    Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 16,
                        vertical: 10,
                      ),
                      color: colors.surfaceContainerLow,
                      child: Row(
                        children: [
                          Icon(Icons.groups_rounded, color: colors.primary),
                          const SizedBox(width: 10),
                          Expanded(
                            child: Text(
                              _t(ar, group.description, group.descriptionAr),
                              style: Theme.of(context).textTheme.bodySmall,
                            ),
                          ),
                        ],
                      ),
                    ),
                  Expanded(
                    child:
                        _messages.isEmpty
                            ? Center(
                              child: Padding(
                                padding: const EdgeInsets.all(24),
                                child: Column(
                                  mainAxisSize: MainAxisSize.min,
                                  children: [
                                    Icon(
                                      Icons.forum_outlined,
                                      size: 44,
                                      color: colors.primary,
                                    ),
                                    const SizedBox(height: 12),
                                    Text(
                                      _t(
                                        ar,
                                        'Start the conversation',
                                        'ابدأ المحادثة',
                                      ),
                                      style:
                                          Theme.of(
                                            context,
                                          ).textTheme.titleLarge,
                                    ),
                                    const SizedBox(height: 5),
                                    Text(
                                      _t(
                                        ar,
                                        'Share a tip or say hello.',
                                        'شارك نصيحة أو ألقِ التحية.',
                                      ),
                                      textAlign: TextAlign.center,
                                    ),
                                  ],
                                ),
                              ),
                            )
                            : ListView.builder(
                              reverse: true,
                              padding: const EdgeInsets.all(16),
                              itemCount: _messages.length,
                              itemBuilder: (context, i) {
                                final m = _messages[i];
                                final mine =
                                    m['user_id'] ==
                                    _client.auth.currentUser?.id;
                                return Align(
                                  alignment:
                                      mine
                                          ? AlignmentDirectional.centerEnd
                                          : AlignmentDirectional.centerStart,
                                  child: InkWell(
                                    onTap:
                                        mine
                                            ? null
                                            : () => openProfile(
                                              context,
                                              m['user_id'] as String,
                                            ),
                                    onLongPress:
                                        mine
                                            ? null
                                            : () => reportContent(
                                              context,
                                              'group_message',
                                              m['id'] as String,
                                            ),
                                    child: Container(
                                      constraints: BoxConstraints(
                                        maxWidth:
                                            MediaQuery.sizeOf(context).width *
                                            .78,
                                      ),
                                      margin: const EdgeInsets.only(bottom: 10),
                                      padding: const EdgeInsets.symmetric(
                                        horizontal: 14,
                                        vertical: 10,
                                      ),
                                      decoration: BoxDecoration(
                                        color:
                                            mine
                                                ? const Color(0xFF2C5D4B)
                                                : colors
                                                    .surfaceContainerHighest,
                                        borderRadius: BorderRadius.circular(18),
                                      ),
                                      child: Column(
                                        crossAxisAlignment:
                                            CrossAxisAlignment.start,
                                        mainAxisSize: MainAxisSize.min,
                                        children: [
                                          Text(
                                            mine
                                                ? _t(ar, 'You', 'أنت')
                                                : _people[m['user_id']]?.name ??
                                                    _t(ar, 'Traveler', 'مسافر'),
                                            style: Theme.of(
                                              context,
                                            ).textTheme.labelSmall?.copyWith(
                                              color: mine ? Colors.white : null,
                                              fontWeight: FontWeight.w800,
                                            ),
                                          ),
                                          const SizedBox(height: 3),
                                          Text(
                                            m['body']?.toString() ?? '',
                                            style: TextStyle(
                                              color: mine ? Colors.white : null,
                                            ),
                                          ),
                                        ],
                                      ),
                                    ),
                                  ),
                                );
                              },
                            ),
                  ),
                  MessageInput(
                    controller: _input,
                    busy: _sending,
                    onSend: () => _send(ar),
                  ),
                ],
              ),
    );
  }
}
