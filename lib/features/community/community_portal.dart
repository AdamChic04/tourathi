import 'dart:async';

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/theme/app_typography.dart';

const _destinations = <String, String>{
  'Petra': 'assets/images/places/maan-petra.webp',
  'Wadi Rum': 'assets/images/places/maan-wadi-rum.webp',
  'Jerash': 'assets/images/places/jerash-roman-city.webp',
  'Dead Sea': 'assets/images/places/madaba-mukawir.webp',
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

String _t(bool ar, String en, String arabic) => ar ? arabic : en;
String _destinationName(String name, bool ar) =>
    ar
        ? const {
              'Petra': 'البتراء',
              'Wadi Rum': 'وادي رم',
              'Jerash': 'جرش',
              'Dead Sea': 'البحر الميت',
            }[name] ??
            name
        : name;

class _DestinationArt extends StatelessWidget {
  const _DestinationArt({
    required this.destination,
    required this.ar,
    this.badge = true,
  });
  final String destination;
  final bool ar;
  final bool badge;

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

class CommunityPortal extends StatefulWidget {
  const CommunityPortal({super.key});
  @override
  State<CommunityPortal> createState() => _CommunityPortalState();
}

class _CommunityPortalState extends State<CommunityPortal> {
  final _client = Supabase.instance.client;
  late Future<List<Map<String, dynamic>>> _stories;

  @override
  void initState() {
    super.initState();
    _stories = _fetch();
  }

  Future<List<Map<String, dynamic>>> _fetch() async => await _client
      .from('portal_stories')
      .select()
      .gt(
        'created_at',
        DateTime.now()
            .toUtc()
            .subtract(const Duration(hours: 24))
            .toIso8601String(),
      )
      .order('created_at', ascending: false)
      .limit(60);

  Future<void> _refresh() async {
    final future = _fetch();
    if (mounted) {
      setState(() {
        _stories = future;
      });
    }
    try {
      await future;
    } catch (_) {
      /* The error state offers a retry. */
    }
  }

  Future<void> _create(bool ar) async {
    final result = await showModalBottomSheet<Map<String, String>>(
      context: context,
      isScrollControlled: true,
      useSafeArea: true,
      builder: (_) => _StoryComposer(ar: ar),
    );
    if (result == null || !mounted) return;
    try {
      await _client.from('portal_stories').insert(result);
      if (mounted) await _refresh();
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              _t(
                ar,
                'Story could not be posted. Please try again.',
                'تعذر نشر القصة. حاول مجددًا.',
              ),
            ),
          ),
        );
      }
    }
  }

  Future<void> _view(Map<String, dynamic> story, bool ar) async {
    final destination = story['destination']?.toString() ?? '';
    final delete = await Navigator.of(context).push<bool>(
      MaterialPageRoute(
        builder:
            (context) => Scaffold(
              appBar: AppBar(title: Text(_t(ar, 'Travel story', 'قصة سفر'))),
              body: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  ClipRRect(
                    borderRadius: BorderRadius.circular(24),
                    child: SizedBox(
                      height: 260,
                      child: Stack(
                        fit: StackFit.expand,
                        children: [
                          _DestinationArt(destination: destination, ar: ar),
                          const _ImageShade(),
                          PositionedDirectional(
                            start: 18,
                            end: 18,
                            bottom: 18,
                            child: Text(
                              _destinationName(destination, ar),
                              style: const TextStyle(
                                color: Colors.white,
                                fontFamily: AppTypography.displayFont,
                                fontFamilyFallback:
                                    AppTypography.displayFallback,
                                fontSize: 28,
                                fontWeight: FontWeight.w800,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 20),
                  Text(
                    _t(ar, 'Story', 'القصة'),
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(
                      color: Theme.of(context).colorScheme.primary,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    story['body']?.toString() ?? '',
                    style: Theme.of(
                      context,
                    ).textTheme.headlineSmall?.copyWith(height: 1.4),
                  ),
                  if (story['user_id'] != null &&
                      story['user_id'] == _client.auth.currentUser?.id) ...[
                    const SizedBox(height: 24),
                    TextButton.icon(
                      onPressed: () async {
                        final confirmed = await showDialog<bool>(
                          context: context,
                          builder:
                              (ctx) => AlertDialog(
                                title: Text(
                                  _t(ar, 'Delete story?', 'حذف القصة؟'),
                                ),
                                actions: [
                                  TextButton(
                                    onPressed: () => Navigator.pop(ctx, false),
                                    child: Text(_t(ar, 'Cancel', 'إلغاء')),
                                  ),
                                  FilledButton(
                                    onPressed: () => Navigator.pop(ctx, true),
                                    child: Text(_t(ar, 'Delete', 'حذف')),
                                  ),
                                ],
                              ),
                        );
                        if (confirmed == true && context.mounted) {
                          Navigator.pop(context, true);
                        }
                      },
                      icon: const Icon(Icons.delete_outline),
                      label: Text(_t(ar, 'Delete story', 'حذف القصة')),
                    ),
                  ],
                ],
              ),
            ),
      ),
    );
    if (delete != true || !mounted) return;
    try {
      await _client.from('portal_stories').delete().eq('id', story['id']);
      if (mounted) await _refresh();
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(_t(ar, 'Delete failed', 'تعذر الحذف'))),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final colors = Theme.of(context).colorScheme;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(_t(ar, 'Community', 'المجتمع')),
        actions: [
          IconButton(
            tooltip: _t(ar, 'Travel chats', 'محادثات السفر'),
            onPressed: () => context.push('/portal-chats'),
            icon: const Icon(Icons.forum_outlined),
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: _refresh,
        child: ListView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.fromLTRB(16, 8, 16, 28),
          children: [
            Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 720),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    ClipRRect(
                      borderRadius: BorderRadius.circular(26),
                      child: SizedBox(
                        height: 222,
                        child: Stack(
                          fit: StackFit.expand,
                          children: [
                            const _DestinationArt(
                              destination: 'Petra',
                              ar: false,
                              badge: false,
                            ),
                            const _ImageShade(),
                            PositionedDirectional(
                              start: 18,
                              end: 18,
                              bottom: 18,
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    _t(ar, 'TOURATHI COMMUNITY', 'مجتمع تراثي'),
                                    style: const TextStyle(
                                      color: AppColors.desertGold,
                                      fontSize: 11,
                                      letterSpacing: 1.5,
                                      fontWeight: FontWeight.w800,
                                    ),
                                  ),
                                  const SizedBox(height: 6),
                                  Text(
                                    _t(
                                      ar,
                                      'Jordan through your eyes',
                                      'الأردن بعيونكم',
                                    ),
                                    style: const TextStyle(
                                      color: Colors.white,
                                      fontFamily: AppTypography.displayFont,
                                      fontFamilyFallback:
                                          AppTypography.displayFallback,
                                      fontSize: 27,
                                      height: 1.15,
                                      fontWeight: FontWeight.w800,
                                    ),
                                  ),
                                  const SizedBox(height: 5),
                                  Text(
                                    _t(
                                      ar,
                                      'Stories, memories and fellow travelers.',
                                      'قصص وذكريات ومسافرون يشاركونك الرحلة.',
                                    ),
                                    style: const TextStyle(
                                      color: Colors.white70,
                                      fontSize: 14,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(height: 24),
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            _t(ar, 'Stories', 'القصص'),
                            style: Theme.of(context).textTheme.headlineSmall
                                ?.copyWith(fontWeight: FontWeight.w800),
                          ),
                        ),
                        TextButton.icon(
                          onPressed: () => _create(ar),
                          icon: const Icon(Icons.add_circle_outline),
                          label: Text(_t(ar, 'Add story', 'إضافة قصة')),
                        ),
                      ],
                    ),
                    Text(
                      _t(
                        ar,
                        'Discover moments shared in the last 24 hours.',
                        'اكتشف اللحظات المنشورة خلال آخر ٢٤ ساعة.',
                      ),
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                    const SizedBox(height: 12),
                    FutureBuilder<List<Map<String, dynamic>>>(
                      future: _stories,
                      builder: (context, snapshot) {
                        if (snapshot.hasError) {
                          return _InlineState(
                            icon: Icons.cloud_off_outlined,
                            text: _t(
                              ar,
                              'Stories are unavailable right now.',
                              'القصص غير متاحة الآن.',
                            ),
                            action: TextButton(
                              onPressed: _refresh,
                              child: Text(_t(ar, 'Retry', 'إعادة المحاولة')),
                            ),
                          );
                        }
                        if (!snapshot.hasData) {
                          return const Padding(
                            padding: EdgeInsets.all(16),
                            child: LinearProgressIndicator(),
                          );
                        }
                        final stories = snapshot.data!;
                        if (stories.isEmpty) {
                          return _InlineState(
                            icon: Icons.auto_stories_outlined,
                            text: _t(
                              ar,
                              'Be the first to share a travel moment.',
                              'كن أول من يشارك لحظة سفر.',
                            ),
                            action: TextButton(
                              onPressed: () => _create(ar),
                              child: Text(_t(ar, 'Create story', 'أنشئ قصة')),
                            ),
                          );
                        }
                        return SizedBox(
                          height: 168,
                          child: ListView.separated(
                            scrollDirection: Axis.horizontal,
                            itemCount: stories.length,
                            separatorBuilder:
                                (_, __) => const SizedBox(width: 10),
                            itemBuilder: (context, index) {
                              final story = stories[index];
                              final destination =
                                  story['destination']?.toString() ?? '';
                              return SizedBox(
                                width: 132,
                                child: Material(
                                  borderRadius: BorderRadius.circular(20),
                                  clipBehavior: Clip.antiAlias,
                                  child: InkWell(
                                    onTap: () => _view(story, ar),
                                    child: Stack(
                                      fit: StackFit.expand,
                                      children: [
                                        _DestinationArt(
                                          destination: destination,
                                          ar: ar,
                                          badge: false,
                                        ),
                                        const _ImageShade(),
                                        PositionedDirectional(
                                          start: 10,
                                          end: 10,
                                          bottom: 10,
                                          child: Text(
                                            _destinationName(destination, ar),
                                            maxLines: 2,
                                            overflow: TextOverflow.ellipsis,
                                            style: const TextStyle(
                                              color: Colors.white,
                                              fontWeight: FontWeight.w800,
                                            ),
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                ),
                              );
                            },
                          ),
                        );
                      },
                    ),
                    const SizedBox(height: 24),
                    Text(
                      _t(ar, 'Explore the community', 'استكشف المجتمع'),
                      style: Theme.of(context).textTheme.headlineSmall
                          ?.copyWith(fontWeight: FontWeight.w800),
                    ),
                    const SizedBox(height: 12),
                    _CommunityLink(
                      icon: Icons.auto_stories_rounded,
                      color: colors.primary,
                      title: _t(
                        ar,
                        'Travel feed & journal',
                        'منشورات ومذكرات السفر',
                      ),
                      subtitle: _t(
                        ar,
                        'Share memories, photos and comments',
                        'شارك الذكريات والصور والتعليقات',
                      ),
                      onTap:
                          () => context.push('/social-journal?tab=community'),
                    ),
                    const SizedBox(height: 10),
                    _CommunityLink(
                      icon: Icons.groups_rounded,
                      color: AppColors.terracotta,
                      title: _t(
                        ar,
                        'Travel group chats',
                        'محادثات مجموعات السفر',
                      ),
                      subtitle: _t(
                        ar,
                        'Find your group and join the conversation',
                        'انضم إلى مجموعتك وابدأ الحوار',
                      ),
                      onTap: () => context.push('/portal-chats'),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _ImageShade extends StatelessWidget {
  const _ImageShade();
  @override
  Widget build(BuildContext context) => const DecoratedBox(
    decoration: BoxDecoration(
      gradient: LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [Color(0x19000000), Color(0xD9000000)],
        stops: [.15, 1],
      ),
    ),
  );
}

class _InlineState extends StatelessWidget {
  const _InlineState({
    required this.icon,
    required this.text,
    required this.action,
  });
  final IconData icon;
  final String text;
  final Widget action;
  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(14),
    decoration: BoxDecoration(
      color: Theme.of(context).colorScheme.surfaceContainerLow,
      borderRadius: BorderRadius.circular(18),
      border: Border.all(color: Theme.of(context).colorScheme.outlineVariant),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Icon(icon, color: Theme.of(context).colorScheme.primary, size: 28),
        const SizedBox(height: 8),
        Text(text),
        action,
      ],
    ),
  );
}

class _CommunityLink extends StatelessWidget {
  const _CommunityLink({
    required this.icon,
    required this.color,
    required this.title,
    required this.subtitle,
    required this.onTap,
  });
  final IconData icon;
  final Color color;
  final String title, subtitle;
  final VoidCallback onTap;
  @override
  Widget build(BuildContext context) => Material(
    color: Theme.of(context).colorScheme.surfaceContainerLow,
    shape: RoundedRectangleBorder(
      borderRadius: BorderRadius.circular(20),
      side: BorderSide(color: Theme.of(context).colorScheme.outlineVariant),
    ),
    clipBehavior: Clip.antiAlias,
    child: InkWell(
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Row(
          children: [
            Container(
              width: 48,
              height: 48,
              alignment: Alignment.center,
              decoration: BoxDecoration(
                color: color.withValues(alpha: .15),
                borderRadius: BorderRadius.circular(15),
              ),
              child: Icon(icon, color: color),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 3),
                  Text(subtitle, style: Theme.of(context).textTheme.bodySmall),
                ],
              ),
            ),
            const Icon(Icons.chevron_right_rounded),
          ],
        ),
      ),
    ),
  );
}

class _StoryComposer extends StatefulWidget {
  const _StoryComposer({required this.ar});
  final bool ar;
  @override
  State<_StoryComposer> createState() => _StoryComposerState();
}

class _StoryComposerState extends State<_StoryComposer> {
  final _input = TextEditingController();
  String _destination = 'Petra';
  @override
  void dispose() {
    _input.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final ar = widget.ar;
    return Padding(
      padding: EdgeInsets.fromLTRB(
        20,
        16,
        20,
        MediaQuery.viewInsetsOf(context).bottom + 20,
      ),
      child: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              _t(ar, 'Share a story', 'شارك قصة'),
              style: Theme.of(
                context,
              ).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w800),
            ),
            const SizedBox(height: 6),
            Text(
              _t(
                ar,
                'Your story is visible for 24 hours.',
                'تظهر قصتك لمدة ٢٤ ساعة.',
              ),
            ),
            const SizedBox(height: 16),
            ClipRRect(
              borderRadius: BorderRadius.circular(18),
              child: SizedBox(
                height: 120,
                child: _DestinationArt(
                  destination: _destination,
                  ar: ar,
                  badge: false,
                ),
              ),
            ),
            const SizedBox(height: 14),
            DropdownButtonFormField<String>(
              initialValue: _destination,
              decoration: InputDecoration(
                labelText: _t(ar, 'Destination', 'الوجهة'),
                border: const OutlineInputBorder(),
              ),
              items: [
                for (final name in _destinations.keys)
                  DropdownMenuItem(
                    value: name,
                    child: Text(_destinationName(name, ar)),
                  ),
              ],
              onChanged: (v) {
                if (v != null) setState(() => _destination = v);
              },
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _input,
              maxLength: 300,
              maxLines: 3,
              onChanged: (_) => setState(() {}),
              decoration: InputDecoration(
                hintText: _t(ar, 'What did you discover?', 'ماذا اكتشفت؟'),
                border: const OutlineInputBorder(),
              ),
            ),
            FilledButton.icon(
              onPressed:
                  _input.text.trim().isEmpty
                      ? null
                      : () => Navigator.pop(context, {
                        'body': _input.text.trim(),
                        'destination': _destination,
                      }),
              icon: const Icon(Icons.send_rounded),
              label: Text(_t(ar, 'Share story', 'شارك القصة')),
            ),
          ],
        ),
      ),
    );
  }
}

class PortalChats extends StatelessWidget {
  const PortalChats({super.key});
  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final colors = Theme.of(context).colorScheme;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(_t(ar, 'Travel chats', 'محادثات السفر')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 680),
          child: ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Text(
                _t(ar, 'Find your travel group', 'اعثر على مجموعة السفر'),
                style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                  fontWeight: FontWeight.w800,
                ),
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
                                      style: Theme.of(
                                        context,
                                      ).textTheme.titleMedium?.copyWith(
                                        fontWeight: FontWeight.w800,
                                      ),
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
      if (mounted) {
        setState(() {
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
                                              ? colors.primaryContainer
                                              : colors.surfaceContainerHighest,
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
                                              : _t(ar, 'Traveler', 'مسافر'),
                                          style: Theme.of(
                                            context,
                                          ).textTheme.labelSmall?.copyWith(
                                            fontWeight: FontWeight.w800,
                                          ),
                                        ),
                                        const SizedBox(height: 3),
                                        Text(m['body']?.toString() ?? ''),
                                      ],
                                    ),
                                  ),
                                );
                              },
                            ),
                  ),
                  SafeArea(
                    top: false,
                    child: Padding(
                      padding: const EdgeInsets.fromLTRB(12, 8, 12, 10),
                      child: Row(
                        children: [
                          Expanded(
                            child: TextField(
                              controller: _input,
                              maxLength: 2000,
                              minLines: 1,
                              maxLines: 4,
                              decoration: InputDecoration(
                                hintText: _t(
                                  ar,
                                  'Write a message',
                                  'اكتب رسالة',
                                ),
                                counterText: '',
                                filled: true,
                                fillColor: colors.surfaceContainerLow,
                                border: OutlineInputBorder(
                                  borderRadius: BorderRadius.circular(24),
                                  borderSide: BorderSide.none,
                                ),
                              ),
                              onSubmitted: (_) => _send(ar),
                            ),
                          ),
                          const SizedBox(width: 8),
                          IconButton.filled(
                            onPressed: _sending ? null : () => _send(ar),
                            tooltip: _t(ar, 'Send', 'إرسال'),
                            icon: const Icon(Icons.send_rounded),
                          ),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
    );
  }
}
