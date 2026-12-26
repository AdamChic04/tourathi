import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../ar/ar_widgets.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key, this.onOpenSearch, this.onOpenMenu});
  final VoidCallback? onOpenSearch, onOpenMenu;
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final _pages = PageController();
  int _slide = 0;
  String? _avatarUrl;
  String _name = '';
  static const _photos = {
    'maan-petra': Heritage.petra,
    'maan-wadi-rum': Heritage.rum,
    'jerash-roman-city': Heritage.jerash,
    'tafilah-dana': Heritage.dana,
  };
  @override
  void initState() {
    super.initState();
    _profile();
  }

  Future<void> _profile() async {
    try {
      final db = Supabase.instance.client;
      final u = db.auth.currentUser;
      if (u == null) return;
      final name = u.userMetadata?['full_name']?.toString().trim() ?? '';
      if (mounted) setState(() => _name = name);
      final path = u.userMetadata?['avatar_path'];
      if (path is String && path.startsWith('${u.id}/')) {
        final url = await db.storage
            .from('profile-avatars')
            .createSignedUrl(path, 3600);
        if (mounted) setState(() => _avatarUrl = url);
      }
    } catch (_) {
      /* Profile picture is optional. */
    }
  }

  @override
  void dispose() {
    _pages.dispose();
    super.dispose();
  }

  List<Place> get _featured => [
    for (final id in _photos.keys)
      ...JordanPlaceSeed.places.where((p) => p.id == id),
  ];
  void _open(String route) => context.push(route);
  Future<void> _account() async {
    await context.push('/profile');
    if (mounted) await _profile();
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    String t(String en, String arabic) => ar ? arabic : en;
    final places = _featured;
    final tools = <(String, String, IconData, String)>[
      ('AI planner', 'المخطط الذكي', Icons.auto_awesome_rounded, '/ai-planner'),
      ('Community', 'المجتمع', Icons.groups_outlined, '/portal-community'),
      ('Chats', 'المحادثات', Icons.forum_outlined, '/portal-chats'),
      ('Marketplace', 'السوق', Icons.storefront_outlined, '/marketplace'),
      ('Rewards', 'المكافآت', Icons.emoji_events_outlined, '/rewards'),
      (
        'Travel wallet',
        'محفظة السفر',
        Icons.account_balance_wallet_outlined,
        '/travel-wallet',
      ),
      (
        'Travel updates',
        'تحديثات السفر',
        Icons.notifications_active_outlined,
        '/travel-updates',
      ),
      ('Passport', 'الجواز', Icons.public, '/jordan-passport'),
      ('Trips', 'الرحلات', Icons.route_outlined, '/organized-trips'),
      ('Explore in AR', 'الواقع المعزز', Icons.view_in_ar_rounded, '/ar-hub'),
      (
        'Time traveler',
        'عبر الزمن',
        Icons.auto_awesome_mosaic_outlined,
        '/ai-image-generator',
      ),
      ('Food', 'الطعام', Icons.restaurant_menu, '/food'),
    ];
    return Scaffold(
      backgroundColor: Heritage.deep,
      body: HeritageBackdrop(
        child: SafeArea(
          bottom: false,
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 860),
              child: ListView(
                padding: const EdgeInsets.fromLTRB(18, 16, 18, 28),
                physics: const BouncingScrollPhysics(),
                children: [
                  Row(
                    children: [
                      IconButton(
                        tooltip: t('Menu', 'القائمة'),
                        onPressed: widget.onOpenMenu,
                        icon: const Icon(
                          Icons.menu_rounded,
                          color: Heritage.gold,
                        ),
                      ),
                      const Icon(
                        Icons.account_balance_outlined,
                        color: Heritage.gold,
                        size: 32,
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'TouRathi',
                              style: Heritage.heading(false, 29),
                            ),
                            Text(
                              t('JORDAN’S LIVING HERITAGE', 'تراث الأردن الحي'),
                              style: Heritage.label.copyWith(fontSize: 9),
                            ),
                          ],
                        ),
                      ),
                      IconButton(
                        tooltip: t('Messages', 'المحادثات'),
                        onPressed: () => _open('/portal-chats'),
                        icon: const Icon(
                          Icons.chat_bubble_outline,
                          color: Heritage.gold,
                        ),
                      ),
                      InkWell(
                        key: const Key('home_profile_button'),
                        onTap: _account,
                        borderRadius: BorderRadius.circular(30),
                        child: Container(
                          padding: const EdgeInsets.all(2),
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            border: Border.all(color: Heritage.gold),
                          ),
                          child: CircleAvatar(
                            radius: 20,
                            backgroundColor: Heritage.panel,
                            foregroundImage:
                                _avatarUrl == null
                                    ? null
                                    : NetworkImage(_avatarUrl!),
                            onForegroundImageError:
                                _avatarUrl == null ? null : (_, __) {},
                            child: const Icon(
                              Icons.person_outline,
                              color: Heritage.gold,
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),
                  Text(
                    _name.isEmpty
                        ? t('Your Jordan awaits', 'الأردن بانتظارك')
                        : t('Welcome, $_name', 'أهلاً، $_name'),
                    style: Heritage.heading(ar, 30),
                  ),
                  const SizedBox(height: 7),
                  Text(
                    t(
                      'Ancient wonders. New memories. Your own story.',
                      'عجائب قديمة وذكريات جديدة وحكايتك الخاصة.',
                    ),
                    style: Heritage.body,
                  ),
                  const ArNearbyBanner(),
                  const SizedBox(height: 17),
                  Material(
                    color: Colors.transparent,
                    child: InkWell(
                      key: const Key('home_search_button'),
                      onTap: widget.onOpenSearch,
                      borderRadius: BorderRadius.circular(28),
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                          vertical: 15,
                          horizontal: 16,
                        ),
                        decoration: Heritage.panelDecoration(radius: 28),
                        child: Row(
                          children: [
                            const Icon(Icons.search, color: Heritage.gold),
                            const SizedBox(width: 12),
                            Expanded(
                              child: Text(
                                t(
                                  'Search destinations and experiences…',
                                  'ابحث عن الوجهات والتجارب…',
                                ),
                                style: Heritage.body,
                              ),
                            ),
                            const Icon(
                              Icons.tune,
                              color: Heritage.gold,
                              size: 20,
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 20),
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          t('Stories & discoveries', 'قصص واكتشافات'),
                          style: Heritage.heading(ar, 21),
                        ),
                      ),
                      TextButton(
                        onPressed: () => _open('/portal-community'),
                        child: Text(
                          t('Community', 'المجتمع'),
                          style: const TextStyle(color: Heritage.gold),
                        ),
                      ),
                    ],
                  ),
                  SizedBox(
                    height: 96,
                    child: ListView(
                      scrollDirection: Axis.horizontal,
                      children: [
                        _circle(
                          t('Your story', 'قصتك'),
                          null,
                          () => _open('/portal-community'),
                        ),
                        for (final p in places)
                          _circle(
                            ar ? p.nameAr : p.name,
                            _photos[p.id],
                            () => _open('/place/${p.id}'),
                          ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                  if (places.isNotEmpty) ...[
                    SizedBox(
                      height: 282,
                      child: PageView.builder(
                        key: const Key('home_featured_carousel'),
                        controller: _pages,
                        itemCount: places.length,
                        onPageChanged: (i) => setState(() => _slide = i),
                        itemBuilder: (context, i) {
                          final p = places[i];
                          return Stack(
                            children: [
                              HeritagePhotoCard(
                                photo: _photos[p.id]!,
                                title: ar ? p.nameAr : p.name,
                                subtitle: ar ? p.locationAr : p.location,
                                eyebrow: t(
                                  'FEATURED DESTINATION',
                                  'وجهة مميزة',
                                ),
                                height: 282,
                                cta: t('Explore destination', 'اكتشف الوجهة'),
                                arabic: ar,
                                onTap: () => _open('/place/${p.id}'),
                              ),
                            ],
                          );
                        },
                      ),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        for (var i = 0; i < places.length; i++)
                          GestureDetector(
                            key: Key('home_dot_$i'),
                            onTap:
                                () => _pages.animateToPage(
                                  i,
                                  duration: const Duration(milliseconds: 300),
                                  curve: Curves.easeOutCubic,
                                ),
                            child: AnimatedContainer(
                              duration: const Duration(milliseconds: 220),
                              width: _slide == i ? 24 : 7,
                              height: 7,
                              margin: const EdgeInsets.symmetric(horizontal: 4),
                              decoration: BoxDecoration(
                                color:
                                    _slide == i
                                        ? Heritage.gold
                                        : Heritage.muted.withValues(alpha: .35),
                                borderRadius: BorderRadius.circular(10),
                              ),
                            ),
                          ),
                      ],
                    ),
                  ],
                  const SizedBox(height: 20),
                  Row(
                    children: [
                      Expanded(
                        child: HeritagePhotoCard(
                          photo: Heritage.rum,
                          title: t('Explore the map', 'استكشف الخريطة'),
                          arabic: ar,
                          icon: Icons.map_outlined,
                          height: 151,
                          onTap: () => _open('/map'),
                        ),
                      ),
                      const SizedBox(width: 11),
                      Expanded(
                        child: HeritagePhotoCard(
                          key: const Key('home_plan_trip_button'),
                          photo: Heritage.dana,
                          title: t('Plan your journey', 'خطط رحلتك'),
                          arabic: ar,
                          icon: Icons.auto_awesome_rounded,
                          height: 151,
                          onTap: () => _open('/ai-planner'),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 24),
                  Text(
                    t('Your journey, your way', 'رحلتك بطريقتك'),
                    style: Heritage.heading(ar, 25),
                  ),
                  const SizedBox(height: 12),
                  LayoutBuilder(
                    builder:
                        (context, c) => GridView(
                          key: const Key('home_more_features_grid'),
                          gridDelegate:
                              SliverGridDelegateWithFixedCrossAxisCount(
                                crossAxisCount:
                                    c.maxWidth > 620
                                        ? 6
                                        : c.maxWidth >= 360
                                        ? 3
                                        : 2,
                                crossAxisSpacing: 9,
                                mainAxisSpacing: 9,
                                mainAxisExtent: 91,
                              ),
                          shrinkWrap: true,
                          physics: const NeverScrollableScrollPhysics(),
                          children: [
                            for (final tool in tools)
                              Material(
                                color: Colors.transparent,
                                child: InkWell(
                                  onTap: () => _open(tool.$4),
                                  borderRadius: BorderRadius.circular(18),
                                  child: Container(
                                    decoration: Heritage.panelDecoration(
                                      radius: 18,
                                    ),
                                    padding: const EdgeInsets.all(6),
                                    child: Column(
                                      mainAxisAlignment:
                                          MainAxisAlignment.center,
                                      children: [
                                        Icon(
                                          tool.$3,
                                          color: Heritage.gold,
                                          size: 25,
                                        ),
                                        const SizedBox(height: 7),
                                        Text(
                                          ar ? tool.$2 : tool.$1,
                                          textAlign: TextAlign.center,
                                          maxLines: 2,
                                          overflow: TextOverflow.ellipsis,
                                          style: const TextStyle(
                                            color: Heritage.cream,
                                            fontSize: 11,
                                            fontWeight: FontWeight.w600,
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                ),
                              ),
                          ],
                        ),
                  ),
                  const SizedBox(height: 24),
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          t('Travel journal', 'مذكرات السفر'),
                          style: Heritage.heading(ar, 25),
                        ),
                      ),
                      TextButton(
                        onPressed: () => _open('/social-journal'),
                        child: Text(
                          t('Open journal', 'افتح المذكرات'),
                          style: const TextStyle(color: Heritage.gold),
                        ),
                      ),
                    ],
                  ),
                  Text(
                    t(
                      'Collect the moments that make Jordan yours.',
                      'احتفظ باللحظات التي تجعل الأردن جزءاً من حكايتك.',
                    ),
                    style: Heritage.body,
                  ),
                  const SizedBox(height: 12),
                  HeritagePhotoCard(
                    photo: Heritage.rum,
                    title: t('Every journey has a story', 'لكل رحلة حكاية'),
                    subtitle: t(
                      'Discover the community and keep your own memories.',
                      'اكتشف المجتمع واحتفظ بذكرياتك.',
                    ),
                    height: 200,
                    arabic: ar,
                    onTap: () => _open('/social-journal'),
                  ),
                  const SizedBox(height: 16),
                  TextButton(
                    onPressed: () => _open('/more'),
                    child: Text(
                      t('All TouRathi experiences', 'جميع تجارب تراثي'),
                      style: const TextStyle(color: Heritage.gold),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _circle(String name, String? photo, VoidCallback onTap) => Padding(
    padding: const EdgeInsetsDirectional.only(end: 4),
    child: InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(18),
      child: SizedBox(
        width: 92,
        child: Column(
          children: [
            Container(
              width: 60,
              height: 60,
              padding: const EdgeInsets.all(3),
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                border: Border.all(color: Heritage.gold, width: 1.8),
              ),
              child: ClipOval(
                child:
                    photo == null
                        ? const ColoredBox(
                          color: Heritage.panel,
                          child: Icon(
                            Icons.add,
                            color: Heritage.gold,
                            size: 29,
                          ),
                        )
                        : Image.asset(
                          photo,
                          fit: BoxFit.cover,
                          errorBuilder:
                              (_, __, ___) => const ColoredBox(
                                color: Heritage.panel,
                                child: Icon(Icons.place, color: Heritage.gold),
                              ),
                        ),
              ),
            ),
            const SizedBox(height: 5),
            Text(
              name,
              textAlign: TextAlign.center,
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(color: Heritage.cream, fontSize: 10.5),
            ),
          ],
        ),
      ),
    ),
  );
}
