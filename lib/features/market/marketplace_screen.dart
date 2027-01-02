import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/example_preview.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/words.dart';
import '../../data/food/restaurant_directory.dart';
import '../food/home_cooks.dart';
import '../food/restaurants_tab.dart';
import '../portals/creative_workshop_directory.dart';
import '../social/social_widgets.dart';
import 'heritage_shops.dart';
import 'market_repository.dart';
import 'product_widgets.dart';
import 'reviews.dart';
import 'shop_screen.dart';

/// Everything local people sell, and the visitor's own orders.
class MarketplaceScreen extends StatefulWidget {
  const MarketplaceScreen({super.key, this.initialTab = 0});
  final int initialTab;
  @override
  State<MarketplaceScreen> createState() => _MarketplaceScreenState();
}

class _MarketplaceScreenState extends State<MarketplaceScreen> {
  List<MarketRow> _goods = const [], _orders = const [];
  bool _loading = true, _busy = false;
  Object? _error;
  late int _tab = widget.initialTab;
  Set<String> _saved = const {}, _rated = const {};
  bool _onlySaved = false;
  String _query = '';
  String? _category;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = _goods.isEmpty && _orders.isEmpty;
      _error = null;
    });
    try {
      final market = MarketRepository.instance;
      final goods = await market.onSale();
      final orders =
          SignInGate.signedIn
              ? await market.orders(selling: false)
              : const <MarketRow>[];
      var saved = const <String>{}, rated = const <String>{};
      if (SignInGate.signedIn) {
        try {
          saved = await market.saved();
          rated = await market.rated();
        } catch (_) {
          // Shopping works without hearts and stars.
        }
      }
      if (mounted) {
        setState(() {
          _goods = goods;
          _orders = orders;
          _saved = saved;
          _rated = rated;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _open(MarketRow product) async {
    final ordered = await Navigator.of(context).push<bool>(
      MaterialPageRoute(builder: (_) => ProductScreen(product: product)),
    );
    if (!mounted || ordered != true) return;
    setState(() => _tab = 2);
    await _load();
  }

  Future<void> _save(String id) async {
    if (!await SignInGate.require(
          context,
          en: 'Create an account to save things you like',
          ar: 'أنشئ حسابًا لحفظ ما يعجبك',
        ) ||
        !mounted) {
      return;
    }
    final on = !_saved.contains(id);
    void show(bool there) => setState(
      () => _saved = there ? {..._saved, id} : ({..._saved}..remove(id)),
    );
    show(on);
    try {
      await MarketRepository.instance.save(id, seller: false, on: on);
    } catch (e) {
      if (!mounted) return;
      show(!on);
      marketFailure(context, e);
    }
  }

  Future<void> _rate(MarketRow order) async {
    if (await askRating(context, order) && mounted) await _load();
  }

  Future<void> _cancel(MarketRow order) async {
    if (_busy ||
        !await askFirst(
          context,
          title: context.say('Cancel this order?', 'إلغاء هذا الطلب؟'),
          detail: '${order['product_name']}',
          yes: context.say('Cancel order', 'إلغاء الطلب'),
        ) ||
        !mounted) {
      return;
    }
    setState(() => _busy = true);
    try {
      await MarketRepository.instance.setOrder(order, 'cancelled');
      await _load();
    } catch (e) {
      if (mounted) marketFailure(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  List<Widget> _shopping(bool ar) {
    final tone = HeritageTone.of(context);
    final q = _query.trim().toLowerCase();
    final shown = [
      for (final p in _goods)
        if ((!_onlySaved ||
                _saved.contains(p['id']) ||
                _saved.contains(p['organizer_id'])) &&
            (_category == null || p['category'] == _category) &&
            '${p['title']} ${p['description']} ${p['seller_name'] ?? ''}'
                .toLowerCase()
                .contains(q))
          p,
    ];
    return [
      Container(
        padding: const EdgeInsets.fromLTRB(18, 14, 14, 14),
        decoration: tone.panelDecoration(),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              context.say(
                'Do you make, grow or cook something?',
                'هل تصنع شيئًا أو تزرعه أو تطبخه؟',
              ),
              style: tone.heading(ar, 17),
            ),
            const SizedBox(height: 8),
            FilledButton.icon(
              key: const Key('market_sell'),
              onPressed: () => context.push('/seller'),
              icon: const Icon(Icons.add_business_outlined, size: 19),
              label: Text(context.say('Sell here', 'بِع هنا')),
            ),
          ],
        ),
      ),
      const SizedBox(height: 14),
      if (_goods.isNotEmpty) ...[
        TextField(
          key: const Key('market_search'),
          onChanged: (v) => setState(() => _query = v),
          decoration: InputDecoration(
            hintText: context.say('Search food and goods', 'ابحث عن منتج'),
            prefixIcon: const Icon(Icons.search_rounded),
          ),
        ),
        const SizedBox(height: 10),
        Wrap(
          spacing: 8,
          children: [
            if (_saved.isNotEmpty)
              FilterChip(
                key: const Key('market_saved'),
                label: Text(context.say('Saved', 'المحفوظات')),
                selected: _onlySaved,
                onSelected: (on) => setState(() => _onlySaved = on),
              ),
            for (final c in [null, ...MarketRepository.categories])
              if (c == null || _goods.any((p) => p['category'] == c))
                ChoiceChip(
                  label: Text(
                    c == null
                        ? context.say('All', 'الكل')
                        : categoryName(context, c),
                  ),
                  selected: _category == c,
                  onSelected: (_) => setState(() => _category = c),
                ),
          ],
        ),
        const SizedBox(height: 12),
        if (shown.isEmpty)
          Text(context.say('Nothing matches.', 'لا نتائج مطابقة.')),
        for (final p in shown)
          ProductCard(
            key: ValueKey(p['id']),
            product: p,
            saved: _saved.contains(p['id']),
            onSave:
                p['organizer_id'] == SignInGate.userId
                    ? null
                    : () => _save('${p['id']}'),
            onTap: () => _open(p),
          ),
      ] else ...[
        Text(
          context.say(
            'No products are on sale yet.',
            'لا توجد منتجات معروضة للبيع بعد.',
          ),
        ),
        const SizedBox(height: 14),
        ExamplePreview(
          arabic: ar,
          message: context.say(
            'What local makers can sell here',
            'ما الذي يمكن للصُنّاع المحليين بيعه هنا',
          ),
          items: const [
            ExampleItem(
              photo: 'assets/images/places/madaba-mosaic-workshops.webp',
              credit: 'Adamina · CC BY 2.0',
              title: 'Handmade mosaics',
              titleAr: 'فسيفساء يدوية',
              detail: 'A Madaba craft tradition',
              detailAr: 'حرفة تقليدية في مادبا',
            ),
            ExampleItem(
              photo: 'assets/images/places/example-weaving.webp',
              credit: 'Ldud · CC BY-SA 3.0',
              title: 'Handwoven rugs',
              titleAr: 'سجاد منسوج يدويًا',
              detail: 'Bani Hamida weaving',
              detailAr: 'نسيج بني حميدة',
            ),
            ExampleItem(
              photo: 'assets/images/places/example-embroidery.webp',
              credit: 'RubyGoes · CC BY 4.0',
              title: 'Embroidery',
              titleAr: 'تطريز',
              detail: 'Traditional Jordanian dress',
              detailAr: 'من الثوب الأردني التقليدي',
            ),
          ],
        ),
      ],
    ];
  }

  List<Widget> _myOrders() => [
    if (_orders.isEmpty)
      SocialEmpty(
        icon: Icons.receipt_long_outlined,
        title: context.say('No orders yet', 'لا توجد طلبات بعد'),
      ),
    for (final o in _orders)
      OrderCard(
        key: ValueKey(o['id']),
        order: o,
        onChat: () => context.push('/chat/${o['organizer_id']}'),
        actions: [
          if (o['status'] == 'pending')
            TextButton(
              onPressed: _busy ? null : () => _cancel(o),
              child: Text(context.say('Cancel', 'إلغاء')),
            ),
          if (o['status'] == 'fulfilled' && !_rated.contains(o['id']))
            FilledButton(
              key: Key('rate_${o['id']}'),
              onPressed: () => _rate(o),
              child: Text(context.say('Rate this product', 'قيّم المنتج')),
            ),
        ],
      ),
  ];

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(context.say('Jordan marketplace', 'سوق الأردن')),
        actions: [
          IconButton(
            tooltip: context.say('Creative workshops', 'ورش إبداعية'),
            icon: const Icon(Icons.palette_outlined),
            onPressed:
                () => Navigator.of(context).push(
                  MaterialPageRoute<void>(
                    builder: (_) => CreativeWorkshopDirectory(arabic: ar),
                  ),
                ),
          ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 760),
          child: RefreshIndicator(
            onRefresh: _load,
            child: ListView(
              key: PageStorageKey('market_$_tab'),
              padding: const EdgeInsets.fromLTRB(16, 10, 16, 30),
              physics: const AlwaysScrollableScrollPhysics(),
              children: [
                // This list is in the app itself and needs no connection.
                if (_tab == 1)
                  const HeritageShopsList()
                else if (_loading || _busy)
                  const LinearProgressIndicator(),
                if (_tab == 1)
                  const SizedBox.shrink()
                else if (_error != null)
                  SocialRetry(error: _error!, onRetry: _load)
                else if (!_loading)
                  ...(_tab == 0 ? _shopping(ar) : _myOrders()),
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
            icon: const Icon(Icons.storefront_outlined),
            label: context.say('Goods', 'البضائع'),
          ),
          NavigationDestination(
            icon: const Icon(Icons.redeem_outlined),
            label: context.say('Gift shops', 'متاجر الهدايا'),
          ),
          NavigationDestination(
            icon: const Icon(Icons.receipt_long_outlined),
            label: context.say('My orders', 'طلباتي'),
          ),
        ],
      ),
    );
  }
}

/// One thing for sale. Returns true when it was ordered.
class ProductScreen extends StatefulWidget {
  const ProductScreen({super.key, required this.product});
  final MarketRow product;
  @override
  State<ProductScreen> createState() => _ProductScreenState();
}

class _ProductScreenState extends State<ProductScreen> {
  final _note = TextEditingController(), _code = TextEditingController();
  int _count = 1;

  /// The discount of the code that was tried last, when it works.
  int? _off;
  bool _busy = false;

  MarketRow get _p => widget.product;
  int get _left => (_p['stock'] as num?)?.toInt() ?? 0;

  @override
  void dispose() {
    _note.dispose();
    _code.dispose();
    super.dispose();
  }

  Future<void> _order() async {
    if (_busy) return;
    if (!await SignInGate.require(
          context,
          en: 'Create an account to order from local makers',
          ar: 'أنشئ حسابًا للطلب من الصنّاع المحليين',
        ) ||
        !mounted) {
      return;
    }
    setState(() => _busy = true);
    try {
      await MarketRepository.instance.order(
        _p,
        _count,
        _note.text.trim(),
        code: _off == null ? '' : _code.text.trim(),
      );
      if (!mounted) return;
      showNotice(
        context,
        'Your order was sent. The seller will answer soon.',
        'أُرسل طلبك. سيرد البائع قريبًا.',
      );
      Navigator.of(context).pop(true);
    } catch (e) {
      if (mounted) {
        setState(() => _busy = false);
        marketFailure(context, e);
      }
    }
  }

  Future<void> _tryCode() async {
    final code = _code.text.trim();
    if (code.isEmpty || _busy) return;
    if (!await SignInGate.require(
          context,
          en: 'Create an account to order from local makers',
          ar: 'أنشئ حسابًا للطلب من الصنّاع المحليين',
        ) ||
        !mounted) {
      return;
    }
    setState(() => _busy = true);
    try {
      final off = await MarketRepository.instance.checkCode(
        '${_p['organizer_id']}',
        code,
      );
      if (!mounted) return;
      setState(() => _off = off);
      if (off == null) {
        showNotice(
          context,
          'This discount code does not work.',
          'رمز الخصم هذا لا يعمل.',
        );
      }
    } catch (e) {
      if (mounted) marketFailure(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    final mine = _p['organizer_id'] == SignInGate.userId;
    final food = _p['category'] == 'food';
    final about = '${_p['description'] ?? ''}'.trim();
    final allergens = '${_p['allergens'] ?? ''}'.trim();
    final full = _p['price_jod'] as num;
    final price = (full * (100 - (_off ?? 0))).round() / 100;
    final ratings = (_p['rating_count'] as num?)?.toInt() ?? 0;
    return Scaffold(
      appBar: AppBar(
        actions: [
          if (!mine && SignInGate.signedIn)
            IconButton(
              tooltip: context.say('Report', 'إبلاغ'),
              onPressed: () => reportContent(context, 'product', '${_p['id']}'),
              icon: const Icon(Icons.flag_outlined),
            ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 680),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(18, 4, 18, 34),
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(24),
                child: SizedBox(
                  height: 280,
                  child: MarketPhoto(_p['photo_path'] as String?, food: food),
                ),
              ),
              const SizedBox(height: 16),
              Text('${_p['title']}', style: tone.heading(ar, 26)),
              const SizedBox(height: 4),
              Text(
                [
                  jod(full),
                  categoryName(context, _p['category']),
                  if (ratings > 0) starsText(_p['rating'] as num, ratings),
                ].join(' · '),
                style: TextStyle(
                  color: tone.accent,
                  fontWeight: FontWeight.w800,
                  fontSize: 16,
                ),
              ),
              if (about.isNotEmpty) ...[
                const SizedBox(height: 12),
                Text(about, style: const TextStyle(height: 1.45)),
              ],
              if (allergens.isNotEmpty)
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(
                    Icons.health_and_safety_outlined,
                    color: tone.accent,
                  ),
                  title: Text(
                    context.say(
                      'Ingredients and allergens',
                      'المكونات ومسببات الحساسية',
                    ),
                  ),
                  subtitle: Text(allergens),
                ),
              const SizedBox(height: 12),
              SellerBox(
                userId: '${_p['organizer_id']}',
                name: '${_p['seller_name'] ?? ''}',
                about: '${_p['title']}',
              ),
              const SizedBox(height: 18),
              if (mine)
                Text(context.say('You are selling this.', 'هذا المنتج لك.'))
              else if (_left == 0)
                Text(context.say('Sold out', 'نفدت الكمية'))
              else ...[
                Row(
                  children: [
                    Expanded(
                      child: Text(
                        context.say('How many?', 'كم قطعة؟'),
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                    ),
                    IconButton.outlined(
                      tooltip: context.say('Fewer', 'أقل'),
                      onPressed:
                          _count > 1 ? () => setState(() => _count--) : null,
                      icon: const Icon(Icons.remove_rounded),
                    ),
                    SizedBox(
                      width: 46,
                      child: Text(
                        '$_count',
                        textAlign: TextAlign.center,
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                    ),
                    IconButton.outlined(
                      key: const Key('order_more'),
                      tooltip: context.say('More', 'أكثر'),
                      onPressed:
                          _count < _left && _count < 100
                              ? () => setState(() => _count++)
                              : null,
                      icon: const Icon(Icons.add_rounded),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: _note,
                  maxLength: 300,
                  minLines: 1,
                  maxLines: 3,
                  decoration: InputDecoration(
                    labelText: context.say(
                      'Note for the seller (optional)',
                      'ملاحظة للبائع (اختياري)',
                    ),
                    hintText: context.say(
                      'When and where you would like to get it',
                      'متى وأين تود استلامه',
                    ),
                  ),
                ),
                Row(
                  children: [
                    Expanded(
                      child: TextField(
                        key: const Key('order_code'),
                        controller: _code,
                        textDirection: TextDirection.ltr,
                        textCapitalization: TextCapitalization.characters,
                        onChanged: (_) {
                          if (_off != null) setState(() => _off = null);
                        },
                        decoration: InputDecoration(
                          labelText: context.say(
                            'Discount code (optional)',
                            'رمز الخصم (اختياري)',
                          ),
                          suffixText: _off == null ? null : '−$_off%',
                        ),
                      ),
                    ),
                    const SizedBox(width: 8),
                    OutlinedButton(
                      key: const Key('order_try_code'),
                      onPressed: _busy ? null : _tryCode,
                      child: Text(context.say('Apply discount', 'تطبيق الخصم')),
                    ),
                  ],
                ),
                const SizedBox(height: 14),
                FilledButton(
                  key: const Key('order_send'),
                  onPressed: _busy ? null : _order,
                  child: Text(
                    ar
                        ? 'اطلب · ${jod(price * _count)}'
                        : tr('Order · {0}', [jod(price * _count)]),
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  context.say(
                    'Nothing is charged in the app. You pay the seller directly.',
                    'لا يتم أي دفع في التطبيق. تدفع للبائع مباشرة.',
                  ),
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ],
              ReviewList(product: '${_p['id']}'),
            ],
          ),
        ),
      ),
    );
  }
}

/// Who sells it, how to get it, and the ways to ask.
class SellerBox extends StatefulWidget {
  const SellerBox({
    super.key,
    required this.userId,
    required this.name,
    required this.about,
    this.ownPage = false,
  });
  final String userId, name, about;

  /// On the seller's own page, which needs no link to itself.
  final bool ownPage;
  @override
  State<SellerBox> createState() => _SellerBoxState();
}

class _SellerBoxState extends State<SellerBox> {
  Shop? _shop;
  HomeCook? _cook;
  bool? _saved;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final shop = await MarketRepository.instance.shopOf(widget.userId);
      final cook =
          shop == null
              ? await HomeCookRepository.instance.of(widget.userId)
              : null;
      if (mounted) {
        setState(() {
          _shop = shop;
          _cook = cook;
        });
      }
    } catch (_) {
      // The name and the message button are enough to buy something.
    }
    if (!SignInGate.signedIn) return;
    try {
      final saved = await MarketRepository.instance.saved();
      if (mounted) setState(() => _saved = saved.contains(widget.userId));
    } catch (_) {
      // Then there is no heart.
    }
  }

  Future<void> _save() async {
    final on = !_saved!;
    setState(() => _saved = on);
    try {
      await MarketRepository.instance.save(
        widget.userId,
        seller: true,
        on: on,
      );
    } catch (e) {
      if (!mounted) return;
      setState(() => _saved = !on);
      marketFailure(context, e);
    }
  }

  @override
  Widget build(BuildContext context) {
    final tone = HeritageTone.of(context);
    final ar = context.isArabicNow;
    final name = _shop?.name ?? _cook?.name ?? widget.name;
    final phone = _shop?.phone ?? _cook?.phone;
    final area = _shop?.area ?? _cook?.area ?? '';
    final governorate = _shop?.governorate ?? _cook?.governorate;
    final handover = _shop?.handover ?? '';
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: tone.panelDecoration(),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            name.isEmpty ? context.say('Local seller', 'بائع محلي') : name,
            style: tone.heading(ar, 19),
          ),
          if (governorate != null)
            Text(
              [
                if (area.isNotEmpty) area,
                areaName(governorate, ar),
              ].join(ar ? '، ' : ', '),
              style: TextStyle(color: tone.accent),
            ),
          if ((_shop?.about ?? _cook?.about) case final String about)
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: Text(about, style: tone.body.copyWith(fontSize: 14)),
            ),
          if (handover.isNotEmpty)
            Padding(
              padding: const EdgeInsets.only(top: 8),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Icon(
                    Icons.local_shipping_outlined,
                    size: 19,
                    color: tone.accent,
                  ),
                  const SizedBox(width: 8),
                  Expanded(child: Text(handover)),
                ],
              ),
            ),
          if (widget.userId != SignInGate.userId)
            Wrap(
              spacing: 6,
              children: [
                if (!widget.ownPage)
                  TextButton.icon(
                    key: const Key('seller_page'),
                    onPressed:
                        () => Navigator.of(context).push(
                          MaterialPageRoute<void>(
                            builder:
                                (_) => ShopScreen(
                                  userId: widget.userId,
                                  name:
                                      name.isEmpty
                                          ? context.say(
                                            'Local seller',
                                            'بائع محلي',
                                          )
                                          : name,
                                ),
                          ),
                        ),
                    icon: const Icon(Icons.storefront_outlined, size: 18),
                    label: Text(
                      context.say('All from this seller', 'كل ما يبيعه'),
                    ),
                  ),
                if (_saved case final saved?)
                  TextButton.icon(
                    key: const Key('seller_save'),
                    onPressed: _save,
                    icon: Icon(
                      saved
                          ? Icons.favorite_rounded
                          : Icons.favorite_border_rounded,
                      size: 18,
                    ),
                    label: Text(
                      saved
                          ? context.say('Saved', 'المحفوظات')
                          : context.say('Save this shop', 'حفظ المتجر'),
                    ),
                  ),
                TextButton.icon(
                  onPressed: () async {
                    if (await SignInGate.require(
                          context,
                          en: 'Create an account to write to the seller',
                          ar: 'أنشئ حسابًا لمراسلة البائع',
                        ) &&
                        context.mounted) {
                      context.push('/chat/${widget.userId}');
                    }
                  },
                  icon: const Icon(Icons.forum_outlined, size: 18),
                  label: Text(context.say('Message', 'مراسلة')),
                ),
                if (phone != null) ...[
                  TextButton.icon(
                    onPressed:
                        () =>
                            openLink(context, Uri(scheme: 'tel', path: phone)),
                    icon: const Icon(Icons.call_outlined, size: 18),
                    label: Text(context.say('Call', 'اتصال')),
                  ),
                  TextButton.icon(
                    onPressed:
                        () => openLink(
                          context,
                          whatsAppLink(
                            phone,
                            ar
                                ? 'مرحبًا، رأيت "${widget.about}" في تراثي.'
                                : tr('Hello, I saw "{0}" on TouRathi.', [
                                  widget.about,
                                ]),
                          ),
                        ),
                    icon: const Icon(Icons.chat_outlined, size: 18),
                    label: const Text('WhatsApp'),
                  ),
                ],
              ],
            ),
        ],
      ),
    );
  }
}
