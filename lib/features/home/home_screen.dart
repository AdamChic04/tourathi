import 'dart:async';

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';
import '../../widgets/common/illustration_badge.dart';

/// TouRathi — streamlined Home screen.
/// Featured destinations use their bundled, attributed location photographs.
const Map<String, String> _photos = {
  'maan-petra': 'assets/images/places/maan-petra.webp',
  'jerash-roman-city': 'assets/images/places/jerash-roman-city.webp',
  'maan-wadi-rum': 'assets/images/places/maan-wadi-rum.webp',
  'tafilah-dana': 'assets/images/places/tafilah-dana.webp',
};

class HomeScreen extends StatefulWidget {
  const HomeScreen({
    super.key,
    this.onOpenSearch,
    this.onOpenMenu,
  });

  /// MainShell owns the tab navigation. Home never pushes a nonexistent route.
  final VoidCallback? onOpenSearch;
  final VoidCallback? onOpenMenu;

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  late final PageController _carouselController;
  Timer? _slideTimer;
  int _slide = 0;

  /// Keep the hero carousel curated without hiding the rest of Jordan.
  List<Place> get _featuredPlaces => JordanPlaceSeed.places
      .where((place) => _photos.containsKey(place.id))
      .toList(growable: false);

  @override
  void initState() {
    super.initState();
    _carouselController = PageController();
    _slideTimer = Timer.periodic(const Duration(seconds: 5), (_) {
      if (!mounted ||
          !_carouselController.hasClients ||
          _featuredPlaces.isEmpty) {
        return;
      }
      final next = (_slide + 1) % _featuredPlaces.length;
      _carouselController.animateToPage(
        next,
        duration: const Duration(milliseconds: 650),
        curve: Curves.easeInOutCubic,
      );
    });
  }

  @override
  void dispose() {
    _slideTimer?.cancel();
    _carouselController.dispose();
    super.dispose();
  }

  void _explore() => widget.onOpenSearch?.call();

  void _viewPlace(Place place) => context.push('/place/${place.id}');

  @override
  Widget build(BuildContext context) {
    final isArabic = context.watch<AppProvider>().isArabic;
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final palette = _HomePalette(isDark);
    final featuredPlaces = _featuredPlaces;

    return Scaffold(
      backgroundColor: palette.background,
      body: SafeArea(
        bottom: false,
        child: ListView(
          physics: const BouncingScrollPhysics(),
          padding: const EdgeInsets.only(bottom: 34),
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(22, 22, 22, 0),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.center,
                children: [
                  Material(
                    color: palette.card,
                    borderRadius: BorderRadius.circular(13),
                    child: IconButton(
                      tooltip: isArabic ? 'التنقل' : 'Open navigation',
                      onPressed: widget.onOpenMenu,
                      icon: Icon(Icons.menu_rounded, color: palette.ink),
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      'TouRathi',
                      style: TextStyle(
                        color: palette.ink,
                        fontWeight: FontWeight.w800,
                        fontSize: 21,
                        letterSpacing: -.7,
                      ),
                    ),
                  ),
                  Material(
                    color: palette.card,
                    borderRadius: BorderRadius.circular(14),
                    child: InkWell(
                      key: const Key('home_profile_button'),
                      borderRadius: BorderRadius.circular(14),
                      onTap: () => context.push('/profile'),
                      child: Padding(
                        padding: const EdgeInsets.all(12),
                        child: Icon(
                          Icons.person_outline_rounded,
                          color: palette.ink,
                          size: 20,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 30),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 22),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    isArabic
                        ? 'الأردن كما لم تره من قبل'
                        : 'FIND YOUR KIND OF WONDER',
                    style: TextStyle(
                      color: palette.accent,
                      fontSize: 11,
                      fontWeight: FontWeight.w800,
                      letterSpacing: isArabic ? 0 : 2.1,
                    ),
                  ),
                  const SizedBox(height: 5),
                  Text(
                    isArabic ? 'أين تأخذك الأردن؟' : 'Find your kind of wonder',
                    style: TextStyle(
                      color: palette.ink,
                      fontSize: 31,
                      height: 1.15,
                      letterSpacing: -.9,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 7),
                  Text(
                    isArabic
                        ? 'حكايات قديمة، وطبيعة مفتوحة، وتجارب محلية.'
                        : 'A slower morning. A desert night. Your Jordan story.',
                    style: TextStyle(
                      color: palette.muted,
                      fontSize: 13,
                      height: 1.4,
                    ),
                  ),
                  const SizedBox(height: 16),
                  Material(
                    color: palette.card,
                    borderRadius: BorderRadius.circular(15),
                    child: InkWell(
                      key: const Key('home_search_button'),
                      borderRadius: BorderRadius.circular(15),
                      onTap: _explore,
                      child: Container(
                        height: 55,
                        padding: const EdgeInsets.symmetric(horizontal: 17),
                        decoration: BoxDecoration(
                          borderRadius: BorderRadius.circular(15),
                          border: Border.all(color: palette.border),
                        ),
                        child: Row(
                          children: [
                            Icon(
                              Icons.search_rounded,
                              color: palette.muted,
                              size: 23,
                            ),
                            const SizedBox(width: 12),
                            Expanded(
                              child: Text(
                                isArabic
                                    ? 'ابحث عن وجهة...'
                                    : 'Search destinations and experiences...',
                                style: TextStyle(
                                  color: palette.muted,
                                  fontSize: 14,
                                ),
                              ),
                            ),
                            Icon(
                              Icons.arrow_forward_ios_rounded,
                              color: palette.muted,
                              size: 13,
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 27),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 22),
              child: Row(
                children: [
                  Expanded(
                    child: Text(
                      isArabic ? 'وجهات تستحق الزيارة' : 'Featured places',
                      style: TextStyle(
                        color: palette.ink,
                        fontSize: 19,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ),
                  Text(
                    isArabic ? 'اسحب للاستكشاف' : 'Swipe to explore',
                    style: TextStyle(color: palette.muted, fontSize: 11.5),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 13),
            SizedBox(
              height: 300,
              child: PageView.builder(
                key: const Key('home_featured_carousel'),
                controller: _carouselController,
                itemCount: featuredPlaces.length,
                onPageChanged: (index) => setState(() => _slide = index),
                itemBuilder: (context, index) {
                  final place = featuredPlaces[index];
                  return Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 22),
                    child: _HeroSlide(
                      place: place,
                      photo: _photos[place.id]!,
                      isArabic: isArabic,
                      onTap: () => _viewPlace(place),
                    ),
                  );
                },
              ),
            ),
            const SizedBox(height: 15),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: List.generate(featuredPlaces.length, (index) {
                final active = _slide == index;
                return GestureDetector(
                  key: Key('home_dot_$index'),
                  onTap:
                      () => _carouselController.animateToPage(
                        index,
                        duration: const Duration(milliseconds: 350),
                        curve: Curves.easeOutCubic,
                      ),
                  child: Container(
                    width: active ? 23 : 6,
                    height: 6,
                    margin: const EdgeInsets.symmetric(horizontal: 3),
                    decoration: BoxDecoration(
                      color:
                          active
                              ? palette.accent
                              : palette.muted.withValues(alpha: .27),
                      borderRadius: BorderRadius.circular(10),
                    ),
                  ),
                );
              }),
            ),
            const SizedBox(height: 25),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 22),
              child: Material(
                color: Colors.transparent,
                borderRadius: BorderRadius.circular(22),
                child: InkWell(
                  key: const Key('home_plan_trip_button'),
                  borderRadius: BorderRadius.circular(22),
                  onTap: () => context.push('/ai-planner'),
                  child: Ink(
                    decoration: BoxDecoration(
                      gradient:
                          isDark
                              ? const LinearGradient(
                                begin: Alignment.topLeft,
                                end: Alignment.bottomRight,
                                colors: [
                                  Color(0xFF263A31),
                                  AppColors.darkCharcoal,
                                ],
                              )
                              : const LinearGradient(
                                begin: Alignment.topLeft,
                                end: Alignment.bottomRight,
                                colors: [AppColors.forest, Color(0xFF245644)],
                              ),
                      borderRadius: BorderRadius.circular(22),
                      border: Border.all(
                        color: Colors.white.withValues(alpha: .10),
                      ),
                      boxShadow: [
                        BoxShadow(
                          color: AppColors.forest.withValues(alpha: .17),
                          blurRadius: 20,
                          offset: const Offset(0, 8),
                        ),
                      ],
                    ),
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(22),
                      child: Stack(
                        children: [
                          PositionedDirectional(
                            end: -20,
                            top: -30,
                            child: Icon(
                              Icons.route_rounded,
                              size: 142,
                              color: Colors.white.withValues(alpha: .055),
                            ),
                          ),
                          Padding(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 17,
                              vertical: 17,
                            ),
                            child: Row(
                              children: [
                                Container(
                                  width: 48,
                                  height: 48,
                                  decoration: BoxDecoration(
                                    color: AppColors.desertGold.withValues(
                                      alpha: .16,
                                    ),
                                    borderRadius: BorderRadius.circular(16),
                                    border: Border.all(
                                      color: AppColors.desertGold.withValues(
                                        alpha: .32,
                                      ),
                                    ),
                                  ),
                                  child: const Icon(
                                    Icons.auto_awesome_rounded,
                                    color: AppColors.desertGold,
                                    size: 23,
                                  ),
                                ),
                                const SizedBox(width: 13),
                                Expanded(
                                  child: Column(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    mainAxisSize: MainAxisSize.min,
                                    children: [
                                      Text(
                                        isArabic
                                            ? 'مخطط رحلتك الشخصي'
                                            : 'YOUR PERSONAL PLANNER',
                                        maxLines: 1,
                                        overflow: TextOverflow.ellipsis,
                                        style: const TextStyle(
                                          color: AppColors.desertGold,
                                          fontSize: 9,
                                          fontWeight: FontWeight.w800,
                                          letterSpacing: 1.1,
                                        ),
                                      ),
                                      const SizedBox(height: 5),
                                      Text(
                                        isArabic
                                            ? 'خطط رحلتك بطريقتك'
                                            : 'Make it your journey',
                                        maxLines: 1,
                                        overflow: TextOverflow.ellipsis,
                                        style: const TextStyle(
                                          color: AppColors.ivoryWhite,
                                          fontWeight: FontWeight.w800,
                                          fontSize: 15,
                                          letterSpacing: -.25,
                                        ),
                                      ),
                                      const SizedBox(height: 3),
                                      Text(
                                        isArabic
                                            ? 'مسار يناسب اهتماماتك وإيقاعك'
                                            : 'A trip shaped around what you love',
                                        maxLines: 1,
                                        overflow: TextOverflow.ellipsis,
                                        style: TextStyle(
                                          color: AppColors.ivoryWhite
                                              .withValues(alpha: .76),
                                          fontSize: 11,
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                                const SizedBox(width: 10),
                                Container(
                                  width: 38,
                                  height: 38,
                                  decoration: const BoxDecoration(
                                    color: AppColors.desertGold,
                                    shape: BoxShape.circle,
                                  ),
                                  child: Icon(
                                    isArabic
                                        ? Icons.arrow_back_rounded
                                        : Icons.arrow_forward_rounded,
                                    color: AppColors.forest,
                                    size: 19,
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
              ),
            ),
            const SizedBox(height: 34),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 22),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    isArabic ? 'أكثر لرحلتك' : 'More to your journey',
                    style: TextStyle(
                      color: palette.ink,
                      fontWeight: FontWeight.w800,
                      fontSize: 19,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    isArabic
                        ? 'ذكريات وأذواق ومكافآت محلية في مكان واحد'
                        : 'Local stories, tastes and rewards in one place',
                    style: TextStyle(color: palette.muted, fontSize: 12),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 14),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 22),
              child: LayoutBuilder(
                builder: (context, constraints) {
                  final columns = constraints.maxWidth >= 680 ? 4 : 2;
                  const features = <({
                    String title,
                    String titleAr,
                    String detail,
                    String detailAr,
                    String route,
                    IconData icon,
                  })>[
                    (
                      title: 'Travel journal',
                      titleAr: 'مذكرات السفر',
                      detail: 'Keep your Jordan memories',
                      detailAr: 'احتفظ بذكريات الأردن',
                      route: '/social-journal',
                      icon: Icons.auto_stories_rounded,
                    ),
                    (
                      title: 'Jordan passport',
                      titleAr: 'جواز الأردن',
                      detail: 'Collect destination stamps',
                      detailAr: 'اجمع أختام الوجهات',
                      route: '/jordan-passport',
                      icon: Icons.confirmation_number_rounded,
                    ),
                    (
                      title: 'Adventure rewards',
                      titleAr: 'مكافآت المغامرة',
                      detail: 'Earn as you explore',
                      detailAr: 'اكسب أثناء الاستكشاف',
                      route: '/rewards',
                      icon: Icons.stars_rounded,
                    ),
                    (
                      title: 'Food in Jordan',
                      titleAr: 'الطعام في الأردن',
                      detail: 'Find local flavors',
                      detailAr: 'اكتشف النكهات المحلية',
                      route: '/food',
                      icon: Icons.restaurant_menu_rounded,
                    ),
                  ];
                  return GridView.builder(
                    key: const Key('home_more_features_grid'),
                    shrinkWrap: true,
                    physics: const NeverScrollableScrollPhysics(),
                    itemCount: features.length,
                    gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                      crossAxisCount: columns,
                      crossAxisSpacing: 11,
                      mainAxisSpacing: 11,
                      mainAxisExtent: 112,
                    ),
                    itemBuilder: (context, index) {
                      final feature = features[index];
                      return _HomeFeatureCard(
                        title: isArabic ? feature.titleAr : feature.title,
                        detail: isArabic ? feature.detailAr : feature.detail,
                        icon: feature.icon,
                        palette: palette,
                        onTap: () => context.push(feature.route),
                      );
                    },
                  );
                },
              ),
            ),
            const SizedBox(height: 28),
          ],
        ),
      ),
    );
  }
}

class _HomePalette {
  _HomePalette(bool dark)
    : background = dark ? const Color(0xFF16251F) : const Color(0xFFF6F3EA),
      card = dark ? const Color(0xFF29382F) : const Color(0xFFFBF9F3),
      ink = dark ? const Color(0xFFFBF9F3) : const Color(0xFF202B25),
      muted = dark ? const Color(0xFFB8C7BE) : const Color(0xFF77796D),
      border = dark ? const Color(0xFF405248) : const Color(0xFFE7E1D2),
      accent = dark ? const Color(0xFFD7AD60) : const Color(0xFF174033),
      gold = const Color(0xFFD7AD60);

  final Color background;
  final Color card;
  final Color ink;
  final Color muted;
  final Color border;
  final Color accent;
  final Color gold;
}

class _PlannerSpotlight extends StatelessWidget {
  const _PlannerSpotlight({
    required this.isArabic,
    required this.palette,
    required this.onTap,
  });

  final bool isArabic;
  final _HomePalette palette;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final mutedWhite = Colors.white.withValues(alpha: .78);
    return ClipRRect(
      borderRadius: BorderRadius.circular(22),
      child: Material(
        color: const Color(0xFF173E34),
        child: InkWell(
          key: const Key('home_ai_planner_button'),
          onTap: onTap,
          child: Stack(
            children: [
              Positioned(
                top: -76,
                right: -46,
                child: Container(
                  width: 184,
                  height: 184,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    border: Border.all(
                      color: Colors.white.withValues(alpha: .08),
                      width: 24,
                    ),
                  ),
                ),
              ),
              Padding(
                padding: const EdgeInsets.all(18),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Container(
                          width: 42,
                          height: 42,
                          decoration: BoxDecoration(
                            color: palette.gold.withValues(alpha: .18),
                            borderRadius: BorderRadius.circular(13),
                          ),
                          child: Icon(
                            Icons.auto_awesome_rounded,
                            color: palette.gold,
                            size: 21,
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Text(
                            isArabic ? 'مخطط الرحلة' : 'YOUR TRIP BUILDER',
                            style: TextStyle(
                              color: mutedWhite,
                              fontSize: 10,
                              fontWeight: FontWeight.w800,
                              letterSpacing: isArabic ? 0 : 1.5,
                            ),
                          ),
                        ),
                        Text(
                          isArabic ? '٦ خطوات' : '6 STEPS',
                          style: TextStyle(
                            color: mutedWhite,
                            fontSize: 10,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 15),
                    Text(
                      isArabic
                          ? 'خطط رحلة تناسبك'
                          : 'Build a trip that feels like yours.',
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 17,
                        height: 1.25,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 5),
                    Text(
                      isArabic
                          ? 'الميزانية · عدد المسافرين · مدة الرحلة'
                          : 'Budget, travelers and trip length — all in a few simple steps.',
                      style: TextStyle(
                        color: mutedWhite,
                        fontSize: 11.5,
                        height: 1.35,
                      ),
                    ),
                    const SizedBox(height: 16),
                    Row(
                      children: [
                        Expanded(
                          child: _PlannerDetail(
                            icon: Icons.account_balance_wallet_outlined,
                            label: isArabic ? 'الميزانية' : 'Budget',
                          ),
                        ),
                        const SizedBox(width: 8),
                        Expanded(
                          child: _PlannerDetail(
                            icon: Icons.groups_2_outlined,
                            label: isArabic ? 'المسافرون' : 'Travelers',
                          ),
                        ),
                        const SizedBox(width: 8),
                        Expanded(
                          child: _PlannerDetail(
                            icon: Icons.calendar_month_outlined,
                            label: isArabic ? 'الأيام' : 'Days',
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    Row(
                      children: [
                        Text(
                          isArabic ? 'ابدأ التخطيط' : 'Start planning',
                          style: TextStyle(
                            color: palette.gold,
                            fontSize: 13,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                        const SizedBox(width: 6),
                        Icon(
                          Icons.arrow_forward_rounded,
                          color: palette.gold,
                          size: 17,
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
    );
  }
}

class _PlannerDetail extends StatelessWidget {
  const _PlannerDetail({required this.icon, required this.label});

  final IconData icon;
  final String label;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 9),
    decoration: BoxDecoration(
      color: Colors.white.withValues(alpha: .09),
      borderRadius: BorderRadius.circular(11),
      border: Border.all(color: Colors.white.withValues(alpha: .09)),
    ),
    child: Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Icon(icon, color: Colors.white.withValues(alpha: .9), size: 14),
        const SizedBox(width: 5),
        Flexible(
          child: Text(
            label,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(
              color: Colors.white,
              fontSize: 10,
              fontWeight: FontWeight.w600,
            ),
          ),
        ),
      ],
    ),
  );
}

class _HomeFeatureCard extends StatelessWidget {
  const _HomeFeatureCard({
    required this.title,
    required this.detail,
    required this.icon,
    required this.palette,
    required this.onTap,
  });

  final String title;
  final String detail;
  final IconData icon;
  final _HomePalette palette;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => Material(
    color: palette.card,
    borderRadius: BorderRadius.circular(18),
    child: InkWell(
      borderRadius: BorderRadius.circular(18),
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.all(13),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(18),
          border: Border.all(color: palette.border),
        ),
        child: Row(
          children: [
            Container(
              width: 42,
              height: 42,
              decoration: BoxDecoration(
                color: palette.gold.withValues(alpha: .18),
                borderRadius: BorderRadius.circular(14),
              ),
              child: Icon(icon, color: palette.accent, size: 21),
            ),
            const SizedBox(width: 11),
            Expanded(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      color: palette.ink,
                      fontSize: 13,
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    detail,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                      color: palette.muted,
                      fontSize: 10.5,
                      height: 1.2,
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(width: 5),
            Icon(
              Icons.arrow_forward_ios_rounded,
              size: 12,
              color: palette.muted,
            ),
          ],
        ),
      ),
    ),
  );
}

class _HeroSlide extends StatelessWidget {
  const _HeroSlide({
    required this.place,
    required this.photo,
    required this.isArabic,
    required this.onTap,
  });

  final Place place;
  final String photo;
  final bool isArabic;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(23),
      child: Material(
        color: const Color(0xFF79543C),
        child: InkWell(
          onTap: onTap,
          child: Stack(
            fit: StackFit.expand,
            children: [
              Hero(
                tag: 'place-photo:${place.id}',
                child: Image.asset(
                  photo,
                  fit: BoxFit.cover,
                  errorBuilder:
                      (_, __, ___) => const ColoredBox(
                        color: Color(0xFF79543C),
                        child: Center(
                          child: Icon(
                            Icons.landscape_outlined,
                            color: Colors.white70,
                            size: 38,
                          ),
                        ),
                      ),
                ),
              ),
              if (place.hasIllustrativeImage)
                Positioned(
                  left: 12,
                  top: 12,
                  child: IllustrationBadge(isArabic: isArabic),
                ),
              const DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    stops: [0, .45, 1],
                    colors: [
                      Color(0x30000000),
                      Color(0x08000000),
                      Color(0xE9000000),
                    ],
                  ),
                ),
              ),
              Positioned(
                top: 17,
                left: 17,
                child: Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 12,
                    vertical: 7,
                  ),
                  decoration: BoxDecoration(
                    color: Colors.black.withValues(alpha: .28),
                    borderRadius: BorderRadius.circular(30),
                    border: Border.all(
                      color: Colors.white.withValues(alpha: .24),
                    ),
                  ),
                  child: Text(
                    isArabic ? 'اكتشف الأردن' : 'JORDAN HIGHLIGHTS',
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 10,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.2,
                    ),
                  ),
                ),
              ),
              Positioned(
                bottom: 21,
                left: 21,
                right: 21,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        const Icon(
                          Icons.place_outlined,
                          color: Colors.white70,
                          size: 14,
                        ),
                        const SizedBox(width: 5),
                        Text(
                          isArabic ? place.locationAr : place.location,
                          style: const TextStyle(
                            color: Colors.white70,
                            fontSize: 12,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 5),
                    Text(
                      isArabic ? place.nameAr : place.name,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 30,
                        fontWeight: FontWeight.w800,
                        letterSpacing: -.8,
                      ),
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: Text(
                            isArabic ? 'ابدأ المغامرة' : 'Discover the story',
                            style: const TextStyle(
                              color: Colors.white70,
                              fontSize: 12.5,
                            ),
                          ),
                        ),
                        Container(
                          width: 42,
                          height: 42,
                          decoration: const BoxDecoration(
                            color: Colors.white,
                            shape: BoxShape.circle,
                          ),
                          child: const Icon(
                            Icons.arrow_outward_rounded,
                            color: Color(0xFF2D2925),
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
    );
  }
}
