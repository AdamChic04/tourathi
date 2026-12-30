import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/theme/app_colors.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/widgets/app_back_leading.dart';

class MoreScreen extends StatelessWidget {
  const MoreScreen({super.key});

  static const _sections = <_MoreSectionData>[
    _MoreSectionData('Community', 'المجتمع', [
      _MoreEntry('Stories and feed', 'القصص والمنشورات', 'Share and discover travel memories', 'شارك واكتشف ذكريات السفر', Icons.dynamic_feed_rounded, '/portal-community'),
      _MoreEntry('Chats', 'المحادثات', 'Private chats and travel groups', 'محادثات خاصة ومجموعات السفر', Icons.forum_rounded, '/portal-chats'),
    ]),
    _MoreSectionData('Plan your journey', 'خطط لرحلتك', [
      _MoreEntry(
        'Jordan Pass',
        'بطاقة Jordan Pass',
        'See if it saves you money',
        'هل توفر عليك المال؟',
        Icons.local_activity_rounded,
        '/jordan-pass',
      ),
      _MoreEntry(
        'Travel wallet',
        'محفظة السفر',
        'Your bookings and tickets',
        'حجوزاتك وتذاكرك',
        Icons.account_balance_wallet_rounded,
        '/travel-wallet',
      ),
      _MoreEntry('Organized trips', 'رحلات منظمة', 'Book trips and events with organizers', 'احجز الرحلات والفعاليات', Icons.event_available_outlined, '/organized-trips'),
      _MoreEntry(
        'My itineraries',
        'خططي المحفوظة',
        'Continue a saved trip',
        'تابع رحلة محفوظة',
        Icons.route_rounded,
        '/my-plans',
      ),
      _MoreEntry(
        'Travel journal',
        'مذكرات السفر',
        'Keep your memories and stories',
        'احتفظ بذكرياتك وقصصك',
        Icons.auto_stories_rounded,
        '/social-journal',
      ),
    ]),
    _MoreSectionData('On the road', 'على الطريق', [
      _MoreEntry(
        'Offline pack',
        'الحزمة دون اتصال',
        'Tickets, pass, contacts and maps',
        'تذاكر وبطاقة وجهات اتصال وخرائط',
        Icons.download_for_offline_rounded,
        '/offline-pack',
      ),
      _MoreEntry(
        'Road trip',
        'رحلة بالسيارة',
        'Fuel, rest stops and views',
        'وقود واستراحات وإطلالات',
        Icons.directions_car_rounded,
        '/road-trip',
      ),
      _MoreEntry(
        'Trail maps',
        'خرائط المسارات',
        'Petra, Dana, Wadi Rum offline',
        'البتراء وضانا ورم دون اتصال',
        Icons.hiking_rounded,
        '/trails',
      ),
      _MoreEntry(
        'Fair prices and cash',
        'أسعار عادلة ونقد',
        'Taxis, tips, water and ATMs',
        'التكسي والإكراميات والماء والصراف',
        Icons.price_check_rounded,
        '/fair-prices',
      ),
    ]),
    _MoreSectionData('Discover more', 'اكتشف المزيد', [
      _MoreEntry(
        'Menu guide',
        'دليل الأطباق',
        'Dishes explained, with allergies',
        'شرح الأطباق ومسببات الحساسية',
        Icons.menu_book_rounded,
        '/dishes',
      ),
      _MoreEntry(
        'Near me now',
        'قريب مني الآن',
        'Places and food close to you, likely open',
        'أماكن وطعام قريبة ومفتوحة غالبًا',
        Icons.near_me_rounded,
        '/near-me',
      ),
      _MoreEntry(
        'Taste Jordan',
        'تذوّق الأردن',
        'Restaurants everywhere and home cooks',
        'مطاعم في كل مكان وطهاة من أهل البلد',
        Icons.restaurant_menu_rounded,
        '/food',
      ),
      _MoreEntry(
        'Jordan marketplace',
        'سوق الأردن',
        'Shop from local makers',
        'تسوّق من صُنّاع محليين',
        Icons.storefront_rounded,
        '/marketplace',
      ),
      _MoreEntry(
        'Jordan passport',
        'جواز الأردن',
        'Tick off the places you have visited',
        'علّم على الأماكن التي زرتها',
        Icons.confirmation_number_rounded,
        '/jordan-passport',
      ),
      _MoreEntry(
        'Adventure rewards',
        'مكافآت المغامرة',
        'Collect rewards as you explore',
        'اجمع المكافآت أثناء الاستكشاف',
        Icons.stars_rounded,
        '/rewards',
      ),
    ]),
    _MoreSectionData('Earn with TouRathi', 'اكسب مع تراثي', [
      _MoreEntry(
        'Sell food and goods',
        'بِع الطعام والبضائع',
        'Portal for sellers and home cooks',
        'بوابة البائعين والطهاة',
        Icons.add_business_rounded,
        '/seller',
      ),
    ]),
    _MoreSectionData('Experiences & help', 'التجارب والمساعدة', [
      _MoreEntry(
        'Explore in AR',
        'استكشف بالواقع المعزز',
        'See monuments as they once looked',
        'شاهد المعالم كما كانت',
        Icons.view_in_ar_rounded,
        '/ar-hub',
      ),
      _MoreEntry(
        'Time traveler AI',
        'مسافر عبر الزمن',
        'Imagine Jordan through history',
        'تخيّل الأردن عبر التاريخ',
        Icons.auto_awesome_rounded,
        '/ai-image-generator',
      ),
      _MoreEntry(
        'Emergency & safety',
        'الطوارئ والسلامة',
        'Important numbers in Jordan',
        'أرقام مهمة في الأردن',
        Icons.health_and_safety_outlined,
        '/emergency',
      ),
    ]),
    _MoreSectionData('Account', 'الحساب', [
      _MoreEntry(
        'My profile',
        'ملفي الشخصي',
        'Posts, followers and private memories',
        'المنشورات والمتابعون والذكريات الخاصة',
        Icons.person_outline_rounded,
        '/profile',
      ),
      _MoreEntry(
        'Language',
        'اللغة',
        'Use the app in your language',
        'استخدم التطبيق بلغتك',
        Icons.translate_rounded,
        '/language',
      ),
      _MoreEntry(
        'Settings',
        'الإعدادات',
        'Language, privacy and your account',
        'اللغة والخصوصية وحسابك',
        Icons.settings_outlined,
        '/settings',
      ),
    ]),
  ];

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final dark = Theme.of(context).brightness == Brightness.dark;
    final ink = dark ? Colors.white : AppColors.darkCharcoal;
    final muted = HeritageTone.of(context).muted;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(ar ? 'المزيد' : tr('More')),
        centerTitle: false,
        actions: [
          IconButton(
            key: const Key('more_language'),
            tooltip: ar ? 'اللغة' : tr('Language'),
            onPressed: () => context.push('/language'),
            icon: const Icon(Icons.translate_rounded),
          ),
        ],
      ),
      body: LayoutBuilder(
        builder: (context, constraints) {
          final columns = constraints.maxWidth > 720 ? 3 : 2;
          return ListView(
            padding: const EdgeInsets.fromLTRB(20, 4, 20, 32),
            children: [
              Container(
                padding: const EdgeInsets.all(21),
                decoration: BoxDecoration(
                  gradient: const LinearGradient(
                    begin: Alignment.topLeft,
                    end: Alignment.bottomRight,
                    colors: [AppColors.forest, Color(0xFF263A31)],
                  ),
                  borderRadius: BorderRadius.circular(24),
                ),
                child: Row(
                  children: [
                    const Icon(
                      Icons.explore_rounded,
                      color: AppColors.desertGold,
                      size: 27,
                    ),
                    const SizedBox(width: 14),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            ar
                                ? 'كل أدوات رحلتك'
                                : tr('Your journey, all together'),
                            style: Heritage.heading(ar, 20),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            ar
                                ? 'خطط، اكتشف، واحتفظ بذكريات الأردن.'
                                : tr('Plan, explore, and keep your Jordan memories.'),
                            style:  TextStyle(
                              color: dark ? Colors.white : Colors.white70,
                              fontSize: 12,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 22),
              for (final section in _sections) ...[
                Padding(
                  padding: const EdgeInsets.only(bottom: 10, top: 6),
                  child: Text(
                    ar ? section.titleAr : tr(section.title),
                    style: HeritageTone.of(context).heading(ar, 19),
                  ),
                ),
                GridView.builder(
                  shrinkWrap: true,
                  physics: const NeverScrollableScrollPhysics(),
                  itemCount: section.items.length,
                  gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                    crossAxisCount: columns,
                    crossAxisSpacing: 10,
                    mainAxisSpacing: 10,
                    mainAxisExtent: 128,
                  ),
                  itemBuilder: (context, index) {
                    final entry = section.items[index];
                    return Card(
                      clipBehavior: Clip.antiAlias,
                      child: InkWell(
                        onTap: () => context.push(entry.route),
                        child: Padding(
                          padding: const EdgeInsets.all(13),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Container(
                                width: 34,
                                height: 34,
                                decoration: BoxDecoration(
                                  color: AppColors.desertGold.withValues(
                                    alpha: .14,
                                  ),
                                  borderRadius: BorderRadius.circular(11),
                                ),
                                child: Icon(
                                  entry.icon,
                                  color: HeritageTone.of(context).accent,
                                  size: 19,
                                ),
                              ),
                              const Spacer(),
                              Text(
                                ar ? entry.titleAr : tr(entry.title),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: TextStyle(
                                  color: ink,
                                  fontWeight: FontWeight.w800,
                                  fontSize: 13,
                                ),
                              ),
                              const SizedBox(height: 3),
                              Text(
                                ar ? entry.detailAr : tr(entry.detail),
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
                                style: TextStyle(
                                  color: muted,
                                  fontSize: 12,
                                  height: 1.2,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    );
                  },
                ),
                const SizedBox(height: 17),
              ],
            ],
          );
        },
      ),
    );
  }
}

class _MoreSectionData {
  const _MoreSectionData(this.title, this.titleAr, this.items);
  final String title, titleAr;
  final List<_MoreEntry> items;
}

class _MoreEntry {
  const _MoreEntry(
    this.title,
    this.titleAr,
    this.detail,
    this.detailAr,
    this.icon,
    this.route,
  );
  final String title, titleAr, detail, detailAr, route;
  final IconData icon;
}
