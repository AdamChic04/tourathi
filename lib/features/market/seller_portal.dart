import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/role_access.dart';
import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/words.dart';
import '../food/home_cooks.dart';
import '../food/taste_jordan_screen.dart';
import '../social/social_widgets.dart';
import '../notices/notices.dart';
import 'discount_codes.dart';
import 'market_repository.dart';
import 'product_form.dart';
import 'product_widgets.dart';
import 'seller_numbers.dart';
import 'shop_form.dart';

/// The workplace of people who sell goods or home-made food and of home cooks:
/// what they offer, who ordered, and their public page.
class SellerPortal extends StatefulWidget {
  const SellerPortal({super.key, this.organizer = false});

  /// Organizers sell without a shop of their own.
  final bool organizer;
  @override
  State<SellerPortal> createState() => _SellerPortalState();
}

class _SellerPortalState extends State<SellerPortal> {
  Shop? _shop;
  HomeCook? _cook;
  List<MarketRow> _goods = const [], _orders = const [];
  int _guests = 0, _tab = 0;
  bool _loading = true, _busy = false;
  Object? _error;

  bool get _cooks => _cook?.status == 'approved' || _cook?.status == 'paused';
  bool get _shopWorks =>
      widget.organizer || (_shop != null && _shop!.status != 'rejected');
  bool get _mayAdd =>
      _shopWorks || (_cook != null && _cook!.status != 'rejected');
  int get _new => _orders.where((o) => o['status'] == 'pending').length;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (mounted) setState(() => _error = null);
    try {
      final me = SignInGate.userId!;
      final market = MarketRepository.instance;
      final got = await Future.wait<Object?>([
        market.shopOf(me),
        HomeCookRepository.instance.of(me),
        market.mine(),
        market.orders(selling: true),
        market.mealRequests(),
      ]);
      if (mounted) {
        setState(() {
          _shop = got[0] as Shop?;
          _cook = got[1] as HomeCook?;
          _goods = got[2]! as List<MarketRow>;
          _orders = got[3]! as List<MarketRow>;
          _guests = got[4]! as int;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _do(Future<void> Function() action) async {
    if (_busy) return;
    setState(() => _busy = true);
    try {
      await action();
      await _load();
    } catch (e) {
      if (mounted) marketFailure(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _openShop() async {
    final saved = await Navigator.of(context).push<bool>(
      MaterialPageRoute(builder: (_) => ShopFormScreen(shop: _shop)),
    );
    if (saved != true || !mounted) return;
    showNotice(context, 'Saved.', 'تم الحفظ.');
    await _load();
  }

  Future<void> _openCook() async {
    await context.push('/home-cook');
    if (mounted) await _load();
  }

  Future<void> _openMeals() async {
    await Navigator.of(
      context,
    ).push(MaterialPageRoute(builder: (_) => const FoodHostWorkspace()));
    if (mounted) await _load();
  }

  Future<void> _edit([MarketRow? product]) async {
    final saved = await Navigator.of(context).push<bool>(
      MaterialPageRoute(
        builder:
            (_) => ProductFormScreen(product: product, foodOnly: !_shopWorks),
      ),
    );
    if (saved != true || !mounted) return;
    setState(() => _tab = 1);
    showNotice(context, 'Saved.', 'تم الحفظ.');
    await _load();
  }

  Future<void> _delete(MarketRow product) async {
    if (await askFirst(
          context,
          title: context.say('Delete this item?', 'حذف هذا المنتج؟'),
          detail: '${product['title']}',
          yes: context.say('Delete', 'حذف'),
        ) &&
        mounted) {
      await _do(() => MarketRepository.instance.deleteProduct(product));
    }
  }

  Future<void> _decide(MarketRow order, String status, String question) async {
    if (await askFirst(
          context,
          title: question,
          detail: '${order['quantity']} × ${order['product_name']}',
          yes: context.say('Yes', 'نعم'),
        ) &&
        mounted) {
      await _do(() => MarketRepository.instance.setOrder(order, status));
    }
  }

  Future<void> _signOut() async {
    final me = SignInGate.userId;
    if (me != null) await RoleAccess.forget(me);
    await Supabase.instance.client.auth.signOut();
    if (mounted) context.go('/login?portal=seller');
  }

  // ---------------------------------------------------------------- home
  Widget _choice({
    required Key key,
    required IconData icon,
    required String title,
    required String detail,
    required VoidCallback onTap,
  }) {
    final tone = HeritageTone.of(context);
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          key: key,
          borderRadius: BorderRadius.circular(22),
          onTap: onTap,
          child: Ink(
            decoration: tone.panelDecoration(),
            padding: const EdgeInsets.all(18),
            child: Row(
              children: [
                Icon(icon, size: 34, color: tone.accent),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(title, style: tone.heading(context.isArabicNow, 18)),
                      const SizedBox(height: 4),
                      Text(detail, style: tone.body),
                    ],
                  ),
                ),
                Icon(Icons.chevron_right_rounded, color: tone.accent),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _status(String name, String status, {required bool shop}) {
    final (icon, text) = switch (status) {
      'approved' => (
        Icons.verified_outlined,
        shop
            ? context.say('Buyers can see your shop', 'متجرك ظاهر للمشترين')
            : context.say('Guests can see you', 'أنت ظاهر للضيوف'),
      ),
      'paused' => (
        Icons.pause_circle_outline_rounded,
        context.say('Paused: hidden for now', 'متوقف: مخفي حاليًا'),
      ),
      'rejected' => (
        Icons.error_outline_rounded,
        context.say(
          'Not approved. Check the details and send them again.',
          'لم تتم الموافقة. راجع التفاصيل ثم أرسلها مجددًا.',
        ),
      ),
      _ => (
        Icons.hourglass_top_rounded,
        shop
            ? context.say(
              'Waiting for review. You can already add food and goods; buyers see them once the shop is approved.',
              'قيد المراجعة. يمكنك إضافة طعامك وبضاعتك الآن، وسيراها المشترون بعد الموافقة على المتجر.',
            )
            : context.say(
              'Waiting for review. You can already add home-made food for sale.',
              'قيد المراجعة. يمكنك الآن إضافة طعام بيتي للبيع.',
            ),
      ),
    };
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: ListTile(
        leading: Icon(icon, color: HeritageTone.of(context).accent),
        title: Text(name),
        subtitle: Text(text),
        trailing: const Icon(Icons.chevron_right_rounded),
        onTap: shop ? _openShop : _openCook,
      ),
    );
  }

  List<Widget> _home(bool ar) {
    final tone = HeritageTone.of(context);
    final starting = _shop == null && _cook == null && !widget.organizer;
    return [
      Text(
        starting
            ? context.say('What would you like to offer?', 'ماذا تود أن تقدّم؟')
            : context.say('Your work today', 'عملك اليوم'),
        style: tone.heading(ar, 25),
      ),
      const SizedBox(height: 6),
      if (starting)
        Text(
          context.say(
            'Choose one or both. It is free, and the TouRathi team checks every new seller once.',
            'اختر أحدهما أو كليهما. التسجيل مجاني، ويراجع فريق تراثي كل بائع جديد مرة واحدة.',
          ),
          style: tone.body.copyWith(fontSize: 14),
        ),
      const SizedBox(height: 16),
      if (_shop case final shop?) _status(shop.name, shop.status, shop: true),
      if (_cook case final cook?)
        _status(
          ar ? 'طاهٍ محلي: ${cook.name}' : tr('Home cook: {0}', [cook.name]),
          cook.status,
          shop: false,
        ),
      if (!starting) ...[
        if (_mayAdd)
          _choice(
            key: const Key('seller_add'),
            icon: Icons.add_a_photo_outlined,
            title: context.say('Add food or goods', 'إضافة طعام أو بضاعة'),
            detail: context.say(
              'A photo, a price and how many you have',
              'صورة وسعر والكمية المتوفرة',
            ),
            onTap: _edit,
          ),
        _choice(
          key: const Key('seller_orders'),
          icon: Icons.receipt_long_outlined,
          title: context.say('Orders', 'الطلبات'),
          detail:
              _new == 0
                  ? context.say('No new orders', 'لا طلبات جديدة')
                  : ar
                  ? 'طلبات جديدة: $_new'
                  : tr('New orders: {0}', [_new]),
          onTap: () => setState(() => _tab = 2),
        ),
        if (_cooks || widget.organizer)
          _choice(
            key: const Key('seller_meals'),
            icon: Icons.dinner_dining_outlined,
            title: context.say('Meals at my home', 'وجبات في بيتي'),
            detail:
                _guests == 0
                    ? context.say(
                      'Dates, seats and guests',
                      'المواعيد والمقاعد والضيوف',
                    )
                    : ar
                    ? 'ضيوف بانتظار ردك: $_guests'
                    : tr('Guests waiting for your answer: {0}', [_guests]),
            onTap: _openMeals,
          ),
      ],
      if (_shop == null && !widget.organizer)
        _choice(
          key: const Key('seller_open_shop'),
          icon: Icons.storefront_outlined,
          title: context.say('Sell goods and food', 'بيع البضائع والطعام'),
          detail: context.say(
            'Crafts, soap, clothes, jars, sweets, bread and more',
            'حرف وصابون وملابس ومونة وحلويات وخبز وغيرها',
          ),
          onTap: _openShop,
        ),
      if (_cook == null && !widget.organizer)
        _choice(
          key: const Key('seller_cook'),
          icon: Icons.soup_kitchen_outlined,
          title: context.say(
            'Cook for guests at home',
            'الطبخ للضيوف في البيت',
          ),
          detail: context.say(
            'Welcome travelers to your table, and sell the food you make',
            'استقبل المسافرين على مائدتك، وبِع الطعام الذي تصنعه',
          ),
          onTap: _openCook,
        ),
    ];
  }

  // --------------------------------------------------------------- goods
  List<Widget> _items() {
    final market = MarketRepository.instance;
    return [
      if (_goods.isEmpty)
        SocialEmpty(
          icon: Icons.shopping_basket_outlined,
          title: context.say('Nothing for sale yet', 'لا شيء للبيع بعد'),
          detail:
              _mayAdd
                  ? context.say(
                    'Add your first item with the button below.',
                    'أضف أول منتج من الزر أدناه.',
                  )
                  : context.say(
                    'Open your shop first, on the first page.',
                    'افتح متجرك أولًا من الصفحة الأولى.',
                  ),
        ),
      for (final p in _goods)
        ProductCard(
          key: ValueKey(p['id']),
          product: p,
          onTap: _busy ? null : () => _edit(p),
          note: [
            p['published'] != true
                ? context.say('Hidden', 'مخفي')
                : p['seller_open'] == false
                ? context.say('Waiting for approval', 'بانتظار الموافقة')
                : context.say('Visible to buyers', 'ظاهر للمشترين'),
            context.isArabicNow
                ? 'المتبقي: ${p['stock']}'
                : tr('Still available: {0}', [p['stock'] as Object]),
          ].join(' · '),
          actions: [
            TextButton(
              onPressed: _busy ? null : () => _edit(p),
              child: Text(context.say('Edit', 'تعديل')),
            ),
            TextButton(
              onPressed:
                  _busy
                      ? null
                      : () => _do(
                        () => market.updateProduct(p, {
                          'published': p['published'] != true,
                        }),
                      ),
              child: Text(
                p['published'] == true
                    ? context.say('Hide', 'إخفاء')
                    : context.say('Show to buyers', 'إظهاره للمشترين'),
              ),
            ),
            TextButton(
              onPressed: _busy ? null : () => _delete(p),
              child: Text(context.say('Delete', 'حذف')),
            ),
          ],
        ),
      const SizedBox(height: 80),
    ];
  }

  // -------------------------------------------------------------- orders
  List<Widget> _orderList() {
    final open = [
      for (final s in const ['pending', 'accepted'])
        ..._orders.where((o) => o['status'] == s),
    ];
    final done = [
      for (final o in _orders)
        if (!open.contains(o)) o,
    ];
    return [
      if (_cooks || (widget.organizer && _guests > 0))
        Card(
          margin: const EdgeInsets.only(bottom: 14),
          child: ListTile(
            leading: const Icon(Icons.dinner_dining_outlined),
            title: Text(
              context.say('Reservations for home meals', 'حجوزات وجبات البيت'),
            ),
            subtitle: Text(
              context.isArabicNow
                  ? 'ضيوف بانتظار ردك: $_guests'
                  : tr('Guests waiting for your answer: {0}', [_guests]),
            ),
            trailing: const Icon(Icons.chevron_right_rounded),
            onTap: _openMeals,
          ),
        ),
      if (_orders.isEmpty)
        SocialEmpty(
          icon: Icons.receipt_long_outlined,
          title: context.say('No orders yet', 'لا توجد طلبات بعد'),
        ),
      for (final o in [...open, ...done])
        OrderCard(
          key: ValueKey(o['id']),
          order: o,
          onChat: () => context.push('/chat/${o['buyer_id']}'),
          actions: [
            if (o['status'] == 'pending') ...[
              FilledButton(
                onPressed:
                    _busy
                        ? null
                        : () => _decide(
                          o,
                          'accepted',
                          context.say('Accept this order?', 'قبول هذا الطلب؟'),
                        ),
                child: Text(context.say('Accept', 'قبول')),
              ),
              TextButton(
                onPressed:
                    _busy
                        ? null
                        : () => _decide(
                          o,
                          'rejected',
                          context.say('Decline this order?', 'رفض هذا الطلب؟'),
                        ),
                child: Text(context.say('Decline', 'رفض')),
              ),
            ],
            if (o['status'] == 'accepted')
              FilledButton(
                onPressed:
                    _busy
                        ? null
                        : () => _decide(
                          o,
                          'fulfilled',
                          context.say(
                            'Did the buyer receive it?',
                            'هل استلمه المشتري؟',
                          ),
                        ),
                child: Text(context.say('Delivered', 'تم التسليم')),
              ),
          ],
        ),
    ];
  }

  // ---------------------------------------------------------------- mine
  List<Widget> _account(bool ar) => [
    if (_shop case final shop?) ...[
      ClipRRect(
        borderRadius: BorderRadius.circular(22),
        child: SizedBox(height: 170, child: MarketPhoto(shop.photoPath)),
      ),
      const SizedBox(height: 12),
      Text(shop.name, style: HeritageTone.of(context).heading(ar, 24)),
      Text(shop.about),
      const SizedBox(height: 10),
      if (shop.status == 'approved' || shop.status == 'paused')
        SwitchListTile(
          contentPadding: EdgeInsets.zero,
          value: shop.status == 'approved',
          onChanged:
              _busy
                  ? null
                  : (on) => _do(
                    () => MarketRepository.instance.setShopStatus(
                      shop.userId,
                      on ? 'approved' : 'paused',
                    ),
                  ),
          title: Text(context.say('Shop is open', 'المتجر مفتوح')),
          subtitle: Text(
            context.say(
              'Turn off during a holiday. Buyers will not see your goods.',
              'أوقفه أثناء الإجازة. لن يرى المشترون بضاعتك.',
            ),
          ),
        ),
    ],
    for (final (icon, title, onTap) in [
      (
        Icons.bar_chart_rounded,
        context.say('My numbers', 'أرقامي'),
        () => Navigator.of(context).push(
          MaterialPageRoute<void>(
            builder:
                (_) => SellerNumbersScreen(
                  orders: _orders,
                  userId: SignInGate.userId!,
                ),
          ),
        ),
      ),
      if (_mayAdd)
        (
          Icons.local_offer_outlined,
          context.say('Discount codes', 'رموز الخصم'),
          () => Navigator.of(context).push(
            MaterialPageRoute<void>(
              builder: (_) => const DiscountCodesScreen(),
            ),
          ),
        ),
      if (_shop != null)
        (
          Icons.edit_outlined,
          context.say('Change shop details', 'تعديل بيانات المتجر'),
          _openShop,
        ),
      if (_cook != null)
        (
          Icons.soup_kitchen_outlined,
          context.say('My cook page', 'صفحتي كطاهٍ'),
          _openCook,
        ),
      (
        Icons.forum_outlined,
        context.say('Chats', 'المحادثات'),
        () => context.push('/portal-chats'),
      ),
      (
        Icons.explore_outlined,
        context.say('Open the visitor app', 'فتح تطبيق الزوار'),
        () => context.go('/tourist'),
      ),
      (
        Icons.settings_outlined,
        context.say('Account settings', 'إعدادات الحساب'),
        () => context.push('/settings'),
      ),
      (Icons.logout_rounded, context.say('Sign out', 'تسجيل الخروج'), _signOut),
    ])
      ListTile(
        contentPadding: EdgeInsets.zero,
        leading: Icon(icon),
        title: Text(title),
        trailing: const Icon(Icons.chevron_right_rounded),
        onTap: onTap,
      ),
  ];

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final pushed = Navigator.of(context).canPop();
    return Scaffold(
      appBar: AppBar(
        title: Text(context.say('Sellers and home cooks', 'البائعون والطهاة')),
        leading:
            pushed
                ? null
                : Icon(
                  Icons.storefront_rounded,
                  color: HeritageTone.of(context).accent,
                ),
        actions: [
          const NoticeBell(),
          IconButton(
            tooltip: context.say('Language', 'اللغة'),
            onPressed: () => context.push('/language'),
            icon: const Icon(Icons.translate_rounded),
          ),
        ],
      ),
      floatingActionButton:
          _tab == 1 && _mayAdd && !_loading && _error == null
              ? FloatingActionButton.extended(
                key: const Key('seller_new'),
                onPressed: _busy ? null : _edit,
                icon: const Icon(Icons.add_rounded),
                label: Text(context.say('Add', 'إضافة')),
              )
              : null,
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 760),
          child: RefreshIndicator(
            onRefresh: _load,
            child: ListView(
              key: PageStorageKey('seller_$_tab'),
              padding: const EdgeInsets.fromLTRB(18, 14, 18, 30),
              physics: const AlwaysScrollableScrollPhysics(),
              children: [
                if (_loading || _busy) const LinearProgressIndicator(),
                if (_error != null) ...[
                  SocialRetry(error: _error!, onRetry: _load),
                  if (_tab == 3) ..._account(ar),
                ] else if (!_loading)
                  ...switch (_tab) {
                    0 => _home(ar),
                    1 => _items(),
                    2 => _orderList(),
                    _ => _account(ar),
                  },
              ],
            ),
          ),
        ),
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _tab,
        onDestinationSelected: (i) => setState(() => _tab = i),
        destinations: [
          NavigationDestination(
            icon: const Icon(Icons.home_outlined),
            label: context.say('Home', 'الرئيسية'),
          ),
          NavigationDestination(
            icon: const Icon(Icons.shopping_basket_outlined),
            label: context.say('For sale', 'للبيع'),
          ),
          NavigationDestination(
            icon: Badge(
              isLabelVisible: _new + _guests > 0,
              label: Text('${_new + _guests}'),
              child: const Icon(Icons.receipt_long_outlined),
            ),
            label: context.say('Orders', 'الطلبات'),
          ),
          NavigationDestination(
            icon: const Icon(Icons.person_outline_rounded),
            label: context.say('My page', 'صفحتي'),
          ),
        ],
      ),
    );
  }
}
