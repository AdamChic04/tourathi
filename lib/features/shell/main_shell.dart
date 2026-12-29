import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../core/widgets/heritage_design.dart';
import '../portals/organizer_discovery_screen.dart';
import '../explore/explore_screen.dart';
import '../home/home_screen.dart';
import '../map/jordan_map_screen.dart';
import '../../core/theme/app_typography.dart';
import '../social/feed_screen.dart';

/// App navigation is available on demand, keeping the travel canvas clear.
class MainShell extends StatefulWidget {
  const MainShell({super.key});

  @override
  State<MainShell> createState() => _MainShellState();
}

class _MainShellState extends State<MainShell>
    with SingleTickerProviderStateMixin {
  final _scaffoldKey = GlobalKey<ScaffoldState>();
  int _index = 0;
  int _previousIndex = 0;
  String _exploreCategory = 'all';
  bool _exploreBackToHome = false;
  bool _mapOpened = false;
  final Set<int> _openedTabs = {0, 1};
  late final AnimationController _tabTransition;

  @override
  void initState() {
    super.initState();
    _tabTransition = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 280),
    )..value = 1;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted) context.read<AppProvider>().refreshPlaces();
    });
  }

  @override
  void dispose() {
    _tabTransition.dispose();
    super.dispose();
  }

  void _select(int tab) {
    if (tab != _index) {
      _previousIndex = _index;
      _tabTransition.forward(from: 0);
    }
    setState(() {
      _index = tab;
      _openedTabs.add(tab);
      if (tab == 4) _mapOpened = true;
      _exploreBackToHome = tab == 1;
      if (tab == 1) _exploreCategory = 'all';
    });
    if (_scaffoldKey.currentState?.isDrawerOpen ?? false) {
      Navigator.of(context).pop();
    }
  }

  /// Android back: close the drawer, then return to Home, then leave the app.
  void _handleBack(bool didPop, Object? result) {
    if (didPop) return;
    final scaffold = _scaffoldKey.currentState;
    if (scaffold?.isDrawerOpen ?? false) {
      scaffold!.closeDrawer();
    } else {
      _select(0);
    }
  }

  void _openExploreSearch() {
    if (_index != 1) {
      _previousIndex = _index;
      _tabTransition.forward(from: 0);
    }
    setState(() {
      _exploreCategory = 'all';
      _exploreBackToHome = true;
      _index = 1;
    });
  }

  @override
  Widget build(BuildContext context) {
    final arabic = context.watch<AppProvider>().isArabic;
    return LayoutBuilder(
      builder: (context, constraints) {
        final wide = constraints.maxWidth >= 1000;
        final shell = Scaffold(
          key: _scaffoldKey,
          drawer: _NavigationDrawer(
            arabic: arabic,
            selectedIndex: _index,
            onSelect: _select,
          ),
          bottomNavigationBar:
              wide
                  ? null
                  : HeritageNav(
                    index: _index,
                    onSelect: _select,
                    items: [
                      (Icons.home_rounded, arabic ? 'الرئيسية' : tr('Home')),
                      (
                        Icons.explore_outlined,
                        arabic ? 'اكتشف' : tr('Discover'),
                      ),
                      (
                        Icons.local_activity_outlined,
                        arabic ? 'أنشطة' : tr('Activities'),
                      ),
                      (
                        Icons.dynamic_feed_rounded,
                        arabic ? 'المجتمع' : tr('Feed'),
                      ),
                      (Icons.map_outlined, arabic ? 'الخريطة' : tr('Map')),
                    ],
                  ),
          body: Row(
            children: [
              if (wide) ...[
                TouristNavigationRail(
                  arabic: arabic,
                  index: _index,
                  onSelect: _select,
                ),
                VerticalDivider(
                  width: 1,
                  color: HeritageTone.of(context).accent.withValues(alpha: .2),
                ),
              ],
              Expanded(
                child: AnimatedBuilder(
                  animation: _tabTransition,
                  builder: (context, _) {
                    final progress = Curves.easeOutCubic.transform(
                      _tabTransition.value,
                    );
                    final direction = _index >= _previousIndex ? 1.0 : -1.0;
                    return Opacity(
                      opacity: .76 + (.24 * progress),
                      child: Transform.translate(
                        offset: Offset(direction * 16 * (1 - progress), 0),
                        child: IndexedStack(
                          index: _index,
                          children: [
                            HomeScreen(
                              onOpenMenu:
                                  () => _scaffoldKey.currentState?.openDrawer(),
                              onOpenSearch: _openExploreSearch,
                            ),
                            ExploreScreen(
                              key: ValueKey(_exploreCategory),
                              initialCategory: _exploreCategory,
                              showBackButton: _exploreBackToHome,
                              onBack: () => _select(0),
                              onOpenMenu:
                                  () => _scaffoldKey.currentState?.openDrawer(),
                            ),
                            if (_openedTabs.contains(2))
                              OrganizerDiscoveryScreen(
                                onOpenMenu:
                                    () =>
                                        _scaffoldKey.currentState?.openDrawer(),
                              )
                            else
                              const SizedBox.shrink(),
                            if (_openedTabs.contains(3))
                              FeedScreen(
                                onOpenMenu:
                                    () =>
                                        _scaffoldKey.currentState?.openDrawer(),
                              )
                            else
                              const SizedBox.shrink(),
                            if (_mapOpened)
                              JordanMapScreen(
                                onOpenMenu:
                                    () =>
                                        _scaffoldKey.currentState?.openDrawer(),
                                onBackToHome: () => _select(0),
                              )
                            else
                              const SizedBox.shrink(),
                          ],
                        ),
                      ),
                    );
                  },
                ),
              ),
            ],
          ),
        );
        return PopScope<Object?>(
          canPop: _index == 0,
          onPopInvokedWithResult: _handleBack,
          child: shell,
        );
      },
    );
  }
}

/// Desktop navigation keeps the tourist's primary destinations visible.
class TouristNavigationRail extends StatelessWidget {
  const TouristNavigationRail({
    super.key,
    required this.arabic,
    required this.index,
    required this.onSelect,
  });
  final bool arabic;
  final int index;
  final ValueChanged<int> onSelect;

  @override
  Widget build(BuildContext context) {
    final tone = HeritageTone.of(context);
    final items = <(IconData, String)>[
      (Icons.home_rounded, arabic ? 'الرئيسية' : tr('Home')),
      (Icons.explore_outlined, arabic ? 'اكتشف' : tr('Discover')),
      (Icons.local_activity_outlined, arabic ? 'أنشطة' : tr('Activities')),
      (Icons.dynamic_feed_rounded, arabic ? 'المجتمع' : tr('Community')),
      (Icons.map_outlined, arabic ? 'الخريطة' : tr('Map')),
    ];
    return SizedBox(
      width: 230,
      child: Material(
        color: tone.page,
        child: SafeArea(
          child: ListView(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 22),
            children: [
              Padding(
                padding: const EdgeInsetsDirectional.fromSTEB(10, 0, 10, 24),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('TouRathi', style: tone.heading(false, 28)),
                    const SizedBox(height: 5),
                    Text(
                      arabic ? 'اكتشف الأردن' : tr('DISCOVER JORDAN'),
                      style: tone.label,
                    ),
                  ],
                ),
              ),
              for (var i = 0; i < items.length; i++)
                Padding(
                  padding: const EdgeInsets.only(bottom: 5),
                  child: Semantics(
                    selected: index == i,
                    child: ListTile(
                      selected: index == i,
                      selectedTileColor: tone.accent.withValues(alpha: .16),
                      selectedColor: tone.accent,
                      textColor: tone.ink,
                      iconColor: tone.accent,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(14),
                      ),
                      leading: Icon(items[i].$1),
                      title: Text(
                        items[i].$2,
                        style: const TextStyle(fontWeight: FontWeight.w600),
                      ),
                      onTap: () => onSelect(i),
                    ),
                  ),
                ),
              Divider(color: tone.panel, height: 32),
              ListTile(
                leading: Icon(Icons.grid_view_rounded, color: tone.accent),
                title: Text(
                  arabic ? 'المزيد من الميزات' : tr('More features'),
                  style: TextStyle(color: tone.ink),
                ),
                onTap: () => context.push('/more'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _NavigationDrawer extends StatelessWidget {
  const _NavigationDrawer({
    required this.arabic,
    required this.selectedIndex,
    required this.onSelect,
  });
  final bool arabic;
  final int selectedIndex;
  final ValueChanged<int> onSelect;

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    final ink = dark ? Colors.white : AppColors.darkCharcoal;
    final muted = dark ? Colors.white : const Color(0xFF777960);
    final primaryNav = dark ? AppColors.desertGold : AppColors.forest;
    final journeyNav = dark ? const Color(0xFFE0A27C) : AppColors.terracotta;
    final items = <(String, String, IconData, int)>[
      ('Home', 'الرئيسية', Icons.home_outlined, 0),
      ('Explore Jordan', 'اكتشف الأردن', Icons.explore_outlined, 1),
      ('Activities', 'الأنشطة', Icons.local_activity_outlined, 2),
      ('Community', 'المجتمع', Icons.dynamic_feed_rounded, 3),
      ('Map', 'الخريطة', Icons.map_outlined, 4),
    ];
    final tools = <(String, String, IconData, String)>[
      (
        'Trip planner',
        'مخطط الرحلات',
        Icons.auto_awesome_outlined,
        '/ai-planner',
      ),
      ('My plans', 'خططي', Icons.route_outlined, '/my-plans'),
      ('Food', 'الطعام', Icons.restaurant_menu_rounded, '/food'),
      ('Near me now', 'قريب مني الآن', Icons.near_me_outlined, '/near-me'),
      (
        'Offline pack',
        'الحزمة دون اتصال',
        Icons.download_for_offline_outlined,
        '/offline-pack',
      ),
      (
        'Road trip',
        'رحلة بالسيارة',
        Icons.directions_car_outlined,
        '/road-trip',
      ),
      (
        'Travel wallet',
        'محفظة السفر',
        Icons.account_balance_wallet_outlined,
        '/travel-wallet',
      ),
      ('More features', 'المزيد', Icons.grid_view_rounded, '/more'),
    ];
    return Drawer(
      width: 340,
      child: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Container(
              padding: const EdgeInsets.fromLTRB(24, 16, 20, 22),
              decoration: const BoxDecoration(
                gradient: AppColors.nightGradient,
                borderRadius: BorderRadius.vertical(
                  bottom: Radius.circular(30),
                ),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Container(
                        width: 42,
                        height: 42,
                        decoration: BoxDecoration(
                          color: Colors.white.withValues(alpha: .12),
                          borderRadius: BorderRadius.circular(15),
                        ),
                        child: const Icon(
                          Icons.explore_rounded,
                          color: AppColors.desertGold,
                        ),
                      ),
                      const SizedBox(width: 12),
                      Text(
                        'TouRathi',
                        style: TextStyle(
                          fontFamily: AppTypography.displayFont,
                          fontFamilyFallback: AppTypography.displayFallback,
                          fontSize: 20,
                          fontWeight: FontWeight.w800,
                          color: AppColors.ivoryWhite,
                          letterSpacing: -.5,
                        ),
                      ),
                      const Spacer(),
                      IconButton(
                        tooltip: arabic ? 'إغلاق' : tr('Close menu'),
                        onPressed: () => Navigator.pop(context),
                        icon: const Icon(
                          Icons.close_rounded,
                          color: AppColors.ivoryWhite,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 19),
                  Text(
                    arabic ? 'الأردن، على طريقتك' : tr('THE KINGDOM, YOUR WAY'),
                    style: TextStyle(
                      color: dark ? Colors.white : AppColors.desertGold,
                      fontSize: 12,
                      fontWeight: FontWeight.w800,
                      letterSpacing: 1.7,
                    ),
                  ),
                  const SizedBox(height: 7),
                  Text(
                    arabic
                        ? 'رحلتك تبدأ من هنا'
                        : tr('A journey worth\nremembering starts here'),
                    style: const TextStyle(
                      color: AppColors.ivoryWhite,
                      fontFamily: AppTypography.displayFont,
                      fontFamilyFallback: AppTypography.displayFallback,
                      fontSize: 20,
                      fontWeight: FontWeight.w700,
                      height: 1.2,
                      letterSpacing: -.4,
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.fromLTRB(14, 20, 14, 12),
                children: [
                  _label(arabic ? 'اكتشف' : tr('DISCOVER'), muted),
                  for (final item in items)
                    ListTile(
                      selected: selectedIndex == item.$4,
                      selectedTileColor: primaryNav.withValues(alpha: .09),
                      contentPadding: const EdgeInsets.symmetric(
                        horizontal: 13,
                        vertical: 2,
                      ),
                      leading: Container(
                        width: 38,
                        height: 38,
                        decoration: BoxDecoration(
                          color:
                              dark
                                  ? Colors.white.withValues(alpha: .08)
                                  : AppColors.forest.withValues(alpha: .08),
                          borderRadius: BorderRadius.circular(13),
                        ),
                        child: Icon(item.$3, color: primaryNav, size: 20),
                      ),
                      title: Text(
                        arabic ? item.$2 : tr(item.$1),
                        style: TextStyle(
                          color:
                              dark
                                  ? Colors.white
                                  : (selectedIndex == item.$4
                                      ? primaryNav
                                      : ink),
                          fontWeight:
                              selectedIndex == item.$4
                                  ? FontWeight.w700
                                  : FontWeight.w600,
                          fontSize: 13,
                        ),
                      ),
                      trailing: Icon(
                        Icons.chevron_right_rounded,
                        color: muted,
                        size: 19,
                      ),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(16),
                      ),
                      onTap: () => onSelect(item.$4),
                    ),
                  const SizedBox(height: 20),
                  _label(arabic ? 'رحلتك' : tr('YOUR JOURNEY'), muted),
                  for (final item in tools)
                    ListTile(
                      contentPadding: const EdgeInsets.symmetric(
                        horizontal: 13,
                        vertical: 2,
                      ),
                      leading: Container(
                        width: 38,
                        height: 38,
                        decoration: BoxDecoration(
                          color:
                              dark
                                  ? Colors.white.withValues(alpha: .08)
                                  : AppColors.terracotta.withValues(alpha: .09),
                          borderRadius: BorderRadius.circular(13),
                        ),
                        child: Icon(item.$3, color: journeyNav, size: 20),
                      ),
                      title: Text(
                        arabic ? item.$2 : tr(item.$1),
                        style: TextStyle(
                          color: ink,
                          fontWeight: FontWeight.w600,
                          fontSize: 13,
                        ),
                      ),
                      trailing: Icon(
                        Icons.chevron_right_rounded,
                        color: muted,
                        size: 19,
                      ),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(16),
                      ),
                      onTap: () {
                        Navigator.pop(context);
                        context.push(item.$4);
                      },
                    ),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(22, 10, 22, 20),
              child: Row(
                children: [
                  const Icon(
                    Icons.auto_awesome_rounded,
                    size: 15,
                    color: AppColors.desertGold,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      arabic
                          ? 'تراثي · الأردن'
                          : tr('Thoughtfully made for Jordan'),
                      style: TextStyle(
                        color: muted,
                        fontSize: 12,
                        letterSpacing: .2,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _label(String label, Color color) => Padding(
    padding: const EdgeInsets.fromLTRB(13, 3, 13, 8),
    child: Text(
      label,
      style: TextStyle(
        color: color,
        fontSize: 12,
        fontWeight: FontWeight.w800,
        letterSpacing: 1.4,
      ),
    ),
  );
}
