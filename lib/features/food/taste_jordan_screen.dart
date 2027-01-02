import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:image_picker/image_picker.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/auth/sign_in_gate.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';
import 'food_screen.dart';
import '../market/shop_review.dart';
import 'home_cooks.dart';
import 'home_food.dart';
import 'restaurants_tab.dart';

typedef FoodRow = Map<String, dynamic>;

const _tablePhoto = 'assets/images/places/taste-jordan-header.webp';
String _s(FoodRow r, String k) => r[k]?.toString() ?? '';
double _price(FoodRow r) => double.tryParse(_s(r, 'price_jod')) ?? 0;
String _money(num n) => '${n.toStringAsFixed(2)} JOD';
String _date(FoodRow r) {
  final date = DateTime.tryParse(_s(r, 'starts_at'));
  return date == null
      ? ''
      : DateFormat('d MMM y · HH:mm').format(date.toLocal());
}

String _status(String status, bool ar) =>
    ar
        ? switch (status) {
          'pending' => 'قيد الانتظار',
          'approved' => 'منشورة',
          'rejected' => 'مرفوضة',
          'archived' => 'مؤرشفة',
          'confirmed' => 'مؤكدة',
          'declined' => 'مرفوضة',
          'cancelled' => 'ملغاة',
          _ => status,
        }
        : switch (status) {
          'pending' => tr('Pending'),
          'approved' => tr('Published'),
          'rejected' => tr('Rejected'),
          'archived' => tr('Archived'),
          'confirmed' => tr('Confirmed'),
          'declined' => tr('Declined'),
          'cancelled' => tr('Cancelled'),
          _ => status,
        };

class _FoodHero extends StatelessWidget {
  const _FoodHero({
    required this.title,
    required this.subtitle,
    required this.ar,
    this.icon = Icons.restaurant_rounded,
  });
  final String title, subtitle;
  final bool ar;
  final IconData icon;
  @override
  Widget build(BuildContext context) => ClipRRect(
    borderRadius: BorderRadius.circular(26),
    child: Stack(
      children: [
        Positioned.fill(
          child: Image.asset(
            _tablePhoto,
            fit: BoxFit.cover,
            errorBuilder:
                (_, __, ___) => const ColoredBox(color: Heritage.forest),
          ),
        ),
        const Positioned.fill(
          child: DecoratedBox(
            decoration: BoxDecoration(
              gradient: LinearGradient(
                colors: [
                  Color(0xF0112F29),
                  Color(0x99112F29),
                  Color(0x6B112F29),
                ],
                begin: Alignment.bottomLeft,
                end: Alignment.topRight,
              ),
            ),
          ),
        ),
        Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(icon, color: Heritage.gold, size: 36),
              const SizedBox(height: 18),
              Text(title, style: Heritage.heading(ar, 34)),
              const SizedBox(height: 8),
              Text(subtitle, style: Heritage.body.copyWith(fontSize: 15)),
              const SizedBox(height: 14),
              Text(
                ar
                    ? 'تصوير: Unai Guerra · CC BY-SA 2.0'
                    : tr('Photo: Unai Guerra · CC BY-SA 2.0'),
                style: const TextStyle(color: Colors.white70, fontSize: 12),
              ),
            ],
          ),
        ),
      ],
    ),
  );
}

class _MealPhoto extends StatefulWidget {
  const _MealPhoto({required this.path});
  final String path;
  @override
  State<_MealPhoto> createState() => _MealPhotoState();
}

class _MealPhotoState extends State<_MealPhoto> {
  // Signed once per photo; rebuilding while searching must not sign it again.
  late Future<String?> _signed = _url(widget.path);
  @override
  void didUpdateWidget(_MealPhoto old) {
    super.didUpdateWidget(old);
    if (old.path != widget.path) _signed = _url(widget.path);
  }

  Future<String?> _url(String path) async {
    if (path.isEmpty) return null;
    try {
      return await Supabase.instance.client.storage
          .from('food-meal-photos')
          .createSignedUrl(path, 600);
    } catch (_) {
      return null;
    }
  }

  @override
  Widget build(BuildContext context) {
    const fallback = ColoredBox(
      color: Heritage.panel,
      child: Center(
        child: Icon(Icons.ramen_dining_rounded, color: Heritage.gold, size: 48),
      ),
    );
    return ClipRRect(
      borderRadius: BorderRadius.circular(18),
      child: SizedBox(
        height: 164,
        width: double.infinity,
        child: FutureBuilder<String?>(
          future: _signed,
          builder:
              (_, snap) =>
                  snap.data == null
                      ? fallback
                      : Image.network(
                        snap.data!,
                        fit: BoxFit.cover,
                        errorBuilder: (_, __, ___) => fallback,
                      ),
        ),
      ),
    );
  }
}

class TasteJordanScreen extends StatefulWidget {
  const TasteJordanScreen({super.key, this.initialTab = 0});
  final int initialTab;
  @override
  State<TasteJordanScreen> createState() => _TasteJordanScreenState();
}

class _TasteJordanScreenState extends State<TasteJordanScreen> {
  final _search = TextEditingController();
  List<FoodRow> meals = [], bookings = [], reviews = [];
  late int tab = widget.initialTab;
  double? maxPrice;
  bool loading = true, busy = false;
  int _refreshes = 0;
  Map<String, String> phones = {};
  String? error;
  bool get ar => context.read<AppProvider>().isArabic;
  String t(String en, String arabic) => ar ? arabic : tr(en);
  SupabaseClient get db => Supabase.instance.client;
  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    if (mounted)
      setState(() {
        loading = true;
        error = null;
      });
    try {
      final user = db.auth.currentUser;
      final m = await db
          .from('food_meals')
          .select()
          .eq('status', 'approved')
          .gt('starts_at', DateTime.now().toUtc().toIso8601String())
          .order('starts_at');
      final b =
          user == null
              ? <FoodRow>[]
              : await db
                  .from('food_meal_bookings')
                  .select()
                  .eq('guest_id', user.id)
                  .order('created_at', ascending: false);
      final ids =
          {
            ...m.map((r) => _s(r, 'id')),
            ...b.map((r) => _s(r, 'meal_id')),
          }.toList();
      final r =
          ids.isEmpty
              ? <FoodRow>[]
              : await db
                  .from('food_meal_reviews')
                  .select()
                  .inFilter('meal_id', ids);
      if (mounted)
        setState(() {
          meals = m;
          bookings = b;
          reviews = r;
        });
      final hosts = {
        for (final x in b)
          if (x['status'] == 'confirmed') _s(x, 'organizer_id'),
      };
      if (hosts.isNotEmpty) {
        try {
          final found = await HomeCookRepository.instance.phonesOf(hosts);
          if (mounted) setState(() => phones = found);
        } catch (_) {
          // The private chat still works.
        }
      }
    } catch (_) {
      if (mounted)
        setState(
          () =>
              error = t(
                'Unable to load live meals. Please retry.',
                'تعذر تحميل الوجبات. حاول مجدداً.',
              ),
        );
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  Future<bool> _write(Future<void> Function() action, String success) async {
    if (busy) return false;
    setState(() => busy = true);
    var saved = false;
    try {
      await action();
      saved = true;
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text(success)));
        await _load();
      }
    } catch (e) {
      if (mounted)
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              e is PostgrestException
                  ? e.message
                  : t('Could not save. Try again.', 'تعذر الحفظ. حاول مجدداً.'),
            ),
          ),
        );
    } finally {
      if (mounted) setState(() => busy = false);
    }
    return saved;
  }

  Future<void> _request(FoodRow meal) async {
    if (!await SignInGate.require(
          context,
          en: 'Create an account to reserve this meal',
          ar: 'أنشئ حسابًا لحجز هذه الوجبة',
        ) ||
        !mounted) {
      return;
    }
    final result = await showDialog<FoodRow>(
      context: context,
      builder: (_) => _BookingDialog(meal: meal, ar: ar),
    );
    if (result == null || !mounted) return;
    final sent = await _write(() async {
      await db.from('food_meal_bookings').insert({
        'meal_id': meal['id'],
        ...result,
      });
    }, t('Request sent to the host.', 'تم إرسال الطلب للمضيف.'));
    if (sent && mounted) setState(() => tab = 2);
  }

  Future<void> _review(FoodRow b) async {
    final data = await showDialog<FoodRow>(
      context: context,
      builder: (_) => _ReviewDialog(ar: ar),
    );
    if (data == null || !mounted) return;
    await _write(() async {
      await db.from('food_meal_reviews').insert({
        'booking_id': b['id'],
        'meal_id': b['meal_id'],
        ...data,
      });
    }, t('Thank you for your review.', 'شكراً لتقييمك.'));
  }

  Future<void> _report(FoodRow meal) async {
    if (!await SignInGate.require(
          context,
          en: 'Sign in to report a meal',
          ar: 'سجل الدخول للإبلاغ عن وجبة',
        ) ||
        !mounted) {
      return;
    }
    final detail = await _textDialog(
      context,
      t('Report this meal', 'الإبلاغ عن الوجبة'),
      t('Describe your concern', 'اشرح سبب البلاغ'),
      requiredText: true,
      max: 1000,
    );
    if (detail == null || !mounted) return;
    await _write(() async {
      await db.from('content_reports').insert({
        'reporter_id': db.auth.currentUser!.id,
        'content_type': 'food_meal',
        'content_id': meal['id'],
        'reason': 'other',
        'details': detail,
      });
    }, t('Report submitted.', 'تم إرسال البلاغ.'));
  }

  bool _matches(String text) =>
      text.toLowerCase().contains(_search.text.trim().toLowerCase());
  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(t('Taste Jordan', 'تذوّق الأردن')),
        actions: [
          IconButton(
            onPressed: loading ? null : _load,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 900),
          child: RefreshIndicator(
            onRefresh: () {
              setState(() => _refreshes++);
              return _load();
            },
            child: ListView(
              padding: const EdgeInsets.fromLTRB(18, 12, 18, 32),
              physics: const AlwaysScrollableScrollPhysics(),
              children: [
                _FoodHero(
                  title: t(
                    'A place at the Jordanian table',
                    'مكانك على المائدة الأردنية',
                  ),
                  subtitle: t(
                    'Restaurants in every governorate, and home-cooked meals with local people.',
                    'مطاعم في كل محافظة، ووجبات بيتية مع أهل البلد.',
                  ),
                  ar: ar,
                ),
                const SizedBox(height: 18),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    ChoiceChip(
                      label: Text(t('Restaurants', 'المطاعم')),
                      selected: tab == 0,
                      onSelected:
                          (_) => setState(() {
                            tab = 0;
                            _search.clear();
                          }),
                    ),
                    ChoiceChip(
                      label: Text(t('Eat with Locals', 'كُل مع أهل البلد')),
                      selected: tab == 1,
                      onSelected:
                          (_) => setState(() {
                            tab = 1;
                            _search.clear();
                          }),
                    ),
                    ChoiceChip(
                      label: Text(t('My reservations', 'حجوزاتي')),
                      selected: tab == 2,
                      onSelected: (_) => setState(() => tab = 2),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                if (busy) const LinearProgressIndicator(),
                if (tab != 2)
                  TextField(
                    controller: _search,
                    onChanged: (_) => setState(() {}),
                    decoration: InputDecoration(
                      prefixIcon: const Icon(Icons.search),
                      hintText: t(
                        'Search names, cities or dishes',
                        'ابحث عن أسماء أو مدن أو أطباق',
                      ),
                      border: const OutlineInputBorder(),
                    ),
                  ),
                if (tab == 0) ...[
                  RestaurantsTab(query: _search.text),
                  const SizedBox(height: 16),
                  FilledButton.icon(
                    onPressed: () => context.push('/dishes'),
                    icon: const Icon(Icons.menu_book_rounded),
                    label: Text(
                      t(
                        'Menu guide: dishes and allergies',
                        'دليل الأطباق ومسببات الحساسية',
                      ),
                    ),
                  ),
                  const SizedBox(height: 8),
                  OutlinedButton.icon(
                    onPressed:
                        () => Navigator.of(context).push(
                          MaterialPageRoute(builder: (_) => const FoodScreen()),
                        ),
                    icon: const Icon(Icons.menu_book_outlined),
                    label: Text(
                      t(
                        'Explore traditional dishes & food culture',
                        'استكشف الأطباق والثقافة الغذائية',
                      ),
                    ),
                  ),
                ],
                if (tab == 1) ...[
                  HomeCooksSection(
                    key: ValueKey(_refreshes),
                    query: _search.text,
                  ),
                  const SizedBox(height: 12),
                  FilledButton.icon(
                    key: const Key('home_kitchens'),
                    onPressed:
                        () => Navigator.of(context).push(
                          MaterialPageRoute<void>(
                            builder: (_) => const HomeFoodScreen(),
                          ),
                        ),
                    icon: const Icon(Icons.soup_kitchen_outlined),
                    label: Text(
                      t(
                        'Home kitchens that take orders',
                        'مطابخ منزلية تستقبل الطلبات',
                      ),
                    ),
                  ),
                  const SizedBox(height: 16),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final budget in <double?>[null, 5, 10, 20])
                        ChoiceChip(
                          label: Text(
                            budget == null
                                ? t('Any price', 'كل الأسعار')
                                : '≤ ${budget.toStringAsFixed(0)} JOD',
                          ),
                          selected: maxPrice == budget,
                          onSelected: (_) => setState(() => maxPrice = budget),
                        ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Text(
                    t('Meals with a date', 'وجبات بمواعيد محددة'),
                    style: Theme.of(context).textTheme.headlineSmall,
                  ),
                  Text(
                    t(
                      'Host-set prices per guest. Exact meeting instructions are shared privately after confirmation.',
                      'السعر لكل ضيف يحدده المضيف. تُرسل تفاصيل اللقاء بشكل خاص بعد التأكيد.',
                    ),
                  ),
                  if (loading)
                    const Center(child: CircularProgressIndicator())
                  else if (error != null)
                    _Retry(text: error!, onTap: _load)
                  else ...[
                    if (meals
                        .where(
                          (m) =>
                              _matches(
                                '${m['title']} ${m['host_name']} ${m['city']} ${m['menu']}',
                              ) &&
                              (maxPrice == null || _price(m) <= maxPrice!),
                        )
                        .isEmpty)
                      Padding(
                        padding: const EdgeInsets.all(22),
                        child: Text(
                          t(
                            'No available matching meals yet. Check back as local hosts join.',
                            'لا توجد وجبات متاحة مطابقة حالياً. عُد لاحقاً.',
                          ),
                        ),
                      ),
                    for (final m in meals.where(
                      (m) =>
                          _matches(
                            '${m['title']} ${m['host_name']} ${m['city']} ${m['menu']}',
                          ) &&
                          (maxPrice == null || _price(m) <= maxPrice!),
                    ))
                      _MealCard(
                        meal: m,
                        ar: ar,
                        reviews:
                            reviews
                                .where((r) => r['meal_id'] == m['id'])
                                .toList(),
                        action: Wrap(
                          spacing: 8,
                          children: [
                            FilledButton(
                              onPressed:
                                  busy ||
                                          bookings.any(
                                            (b) =>
                                                b['meal_id'] == m['id'] &&
                                                [
                                                  'pending',
                                                  'confirmed',
                                                ].contains(b['status']),
                                          )
                                      ? null
                                      : () => _request(m),
                              child: Text(t('Request reservation', 'طلب حجز')),
                            ),
                            TextButton.icon(
                              onPressed: busy ? null : () => _report(m),
                              icon: const Icon(Icons.flag_outlined),
                              label: Text(t('Report', 'إبلاغ')),
                            ),
                          ],
                        ),
                      ),
                  ],
                ],
                if (tab == 2) ...[
                  Text(
                    t('My meal reservations', 'حجوزات الوجبات'),
                    style: Theme.of(context).textTheme.headlineSmall,
                  ),
                  if (loading)
                    const Center(child: CircularProgressIndicator())
                  else if (error != null)
                    _Retry(text: error!, onTap: _load)
                  else ...[
                    if (bookings.isEmpty)
                      Padding(
                        padding: const EdgeInsets.all(20),
                        child: Text(
                          t(
                            'No meal reservations yet.',
                            'لا توجد حجوزات وجبات بعد.',
                          ),
                        ),
                      ),
                    for (final b in bookings)
                      Card(
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                _s(b, 'meal_title'),
                                style: Theme.of(context).textTheme.titleLarge,
                              ),
                              Text(
                                '${_date(b)} · ${_status(_s(b, 'status'), ar)}',
                              ),
                              Text(
                                '${b['party_size']} × ${_money(_price(b))} = ${_money(_price(b) * (b['party_size'] as num))}',
                              ),
                              if (b['status'] == 'confirmed') ...[
                                const SizedBox(height: 8),
                                Text(
                                  t(
                                    'Private meeting instructions',
                                    'تفاصيل اللقاء الخاصة',
                                  ),
                                  style:
                                      Theme.of(context).textTheme.titleMedium,
                                ),
                                SelectableText(_s(b, 'meeting_instructions')),
                                Wrap(
                                  spacing: 8,
                                  children: [
                                    OutlinedButton.icon(
                                      onPressed:
                                          () => context.push(
                                            '/chat/${b['organizer_id']}',
                                          ),
                                      icon: const Icon(Icons.send_outlined),
                                      label: Text(
                                        t('Message the cook', 'راسل الطاهي'),
                                      ),
                                    ),
                                    if (phones[b['organizer_id']]
                                        case final phone?)
                                      OutlinedButton.icon(
                                        onPressed:
                                            () => openLink(
                                              context,
                                              whatsAppLink(
                                                phone,
                                                t(
                                                  tr(
                                                    'Hi, I booked {0} for {1}, {2} guests.',
                                                    [
                                                      b['meal_title'],
                                                      _date(b),
                                                      b['party_size'],
                                                    ],
                                                  ),
                                                  'مرحبًا، حجزت ${b['meal_title']} بتاريخ ${_date(b)} لعدد ${b['party_size']}.',
                                                ),
                                              ),
                                            ),
                                        icon: const Icon(Icons.chat_outlined),
                                        label: const Text('WhatsApp'),
                                      ),
                                  ],
                                ),
                              ],
                              if ([
                                    'pending',
                                    'confirmed',
                                  ].contains(b['status']) &&
                                  (DateTime.tryParse(
                                        _s(b, 'starts_at'),
                                      )?.isAfter(DateTime.now()) ??
                                      false))
                                TextButton(
                                  onPressed:
                                      busy
                                          ? null
                                          : () => _write(
                                            () async {
                                              await db
                                                  .from('food_meal_bookings')
                                                  .update({
                                                    'status': 'cancelled',
                                                  })
                                                  .eq('id', b['id'])
                                                  .select()
                                                  .single();
                                            },
                                            t(
                                              'Reservation cancelled.',
                                              'تم إلغاء الحجز.',
                                            ),
                                          ),
                                  child: Text(
                                    t('Cancel reservation', 'إلغاء الحجز'),
                                  ),
                                ),
                              if (b['status'] == 'confirmed' &&
                                  (DateTime.tryParse(
                                        _s(b, 'starts_at'),
                                      )?.isBefore(DateTime.now()) ??
                                      false) &&
                                  !reviews.any(
                                    (r) => r['booking_id'] == b['id'],
                                  ))
                                OutlinedButton.icon(
                                  onPressed: busy ? null : () => _review(b),
                                  icon: const Icon(Icons.star_outline),
                                  label: Text(t('Review meal', 'قيّم الوجبة')),
                                ),
                            ],
                          ),
                        ),
                      ),
                  ],
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _Retry extends StatelessWidget {
  const _Retry({required this.text, required this.onTap});
  final String text;
  final VoidCallback onTap;
  @override
  Widget build(BuildContext context) => Column(
    children: [
      Text(text),
      IconButton(
        onPressed: onTap,
        icon: const Icon(Icons.refresh),
        tooltip:
            context.read<AppProvider>().isArabic
                ? 'إعادة المحاولة'
                : tr('Retry'),
      ),
    ],
  );
}

/// A meal with its photo, date, price and allergens.
class MealListing extends StatelessWidget {
  const MealListing({super.key, required this.meal, required this.ar});
  final FoodRow meal;
  final bool ar;
  @override
  Widget build(BuildContext context) =>
      _MealCard(meal: meal, ar: ar, action: const SizedBox.shrink());
}

class _MealCard extends StatelessWidget {
  const _MealCard({
    required this.meal,
    required this.ar,
    required this.action,
    this.reviews = const [],
  });
  final FoodRow meal;
  final bool ar;
  final Widget action;
  final List<FoodRow> reviews;
  @override
  Widget build(BuildContext context) {
    final rating =
        reviews.isEmpty
            ? null
            : reviews.map((r) => r['rating'] as num).reduce((a, b) => a + b) /
                reviews.length;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _MealPhoto(path: _s(meal, 'photo_path')),
            const SizedBox(height: 12),
            Text(
              _s(meal, 'title'),
              style: Theme.of(context).textTheme.titleLarge,
            ),
            Text('${meal['host_name']} · ${meal['city']}'),
            Text(
              '${_date(meal)} · ${meal['capacity']} ${ar ? 'ضيوف كحد أقصى' : tr('guest capacity')}',
            ),
            const SizedBox(height: 8),
            Text(
              '${_money(_price(meal))} / ${ar ? 'ضيف' : tr('guest')}',
              style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 19),
            ),
            const SizedBox(height: 8),
            Text(_s(meal, 'menu')),
            const SizedBox(height: 5),
            Text(
              '${ar ? 'معلومات الحساسية' : tr('Allergens')}: ${meal['allergens']}',
            ),
            if (_s(meal, 'dietary_options').isNotEmpty)
              Text(
                '${ar ? 'خيارات غذائية' : tr('Dietary options')}: ${meal['dietary_options']}',
              ),
            if (rating != null) ...[
              const SizedBox(height: 6),
              Text(
                '★ ${rating.toStringAsFixed(1)} · ${reviews.length} ${ar ? 'تقييمات' : tr('booking reviews')}',
              ),
              for (final r in reviews.take(3))
                if (_s(r, 'comment').isNotEmpty) Text('“${r['comment']}”'),
            ],
            const SizedBox(height: 8),
            action,
          ],
        ),
      ),
    );
  }
}

class _BookingDialog extends StatefulWidget {
  const _BookingDialog({required this.meal, required this.ar});
  final FoodRow meal;
  final bool ar;
  @override
  State<_BookingDialog> createState() => _BookingDialogState();
}

class _BookingDialogState extends State<_BookingDialog> {
  final name = TextEditingController();
  final form = GlobalKey<FormState>();
  int guests = 1;
  @override
  void dispose() {
    name.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(widget.ar ? 'طلب حجز وجبة' : tr('Request a meal')),
    content: SingleChildScrollView(
      child: Form(
        key: form,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(_s(widget.meal, 'title')),
            const SizedBox(height: 12),
            TextFormField(
              controller: name,
              maxLength: 80,
              decoration: InputDecoration(
                labelText: widget.ar ? 'اسم الضيف' : tr('Guest name'),
              ),
              validator:
                  (v) =>
                      (v ?? '').trim().length < 2
                          ? (widget.ar ? 'أدخل الاسم' : tr('Enter a name'))
                          : null,
            ),
            DropdownButtonFormField<int>(
              value: guests,
              decoration: InputDecoration(
                labelText: widget.ar ? 'عدد الضيوف' : tr('Guests'),
              ),
              items: [
                for (var i = 1; i <= (widget.meal['capacity'] as int); i++)
                  DropdownMenuItem(value: i, child: Text('$i')),
              ],
              onChanged: (v) => setState(() => guests = v ?? 1),
            ),
            const SizedBox(height: 10),
            Text(
              _money(_price(widget.meal) * guests),
              style: Theme.of(context).textTheme.titleLarge,
            ),
            Text(
              widget.ar
                  ? 'هذا طلب حجز وليس عملية دفع. ناقش الحساسية مع المضيف قبل تناول الوجبة.'
                  : tr(
                    'This is a reservation request, not a payment. Discuss allergies with your host before eating.',
                  ),
            ),
          ],
        ),
      ),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: Text(widget.ar ? 'رجوع' : tr('Back')),
      ),
      FilledButton(
        onPressed: () {
          if (form.currentState!.validate())
            Navigator.pop(context, {
              'guest_name': name.text.trim(),
              'party_size': guests,
            });
        },
        child: Text(widget.ar ? 'إرسال الطلب' : tr('Send request')),
      ),
    ],
  );
}

class _ReviewDialog extends StatefulWidget {
  const _ReviewDialog({required this.ar});
  final bool ar;
  @override
  State<_ReviewDialog> createState() => _ReviewDialogState();
}

class _ReviewDialogState extends State<_ReviewDialog> {
  int rating = 5;
  final comment = TextEditingController();
  @override
  void dispose() {
    comment.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(widget.ar ? 'تقييم الوجبة' : tr('Review your meal')),
    content: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Wrap(
          children: [
            for (var i = 1; i <= 5; i++)
              IconButton(
                tooltip: widget.ar ? '$i من ٥ نجوم' : tr('{0} stars', [i]),
                onPressed: () => setState(() => rating = i),
                icon: Icon(
                  i <= rating ? Icons.star : Icons.star_border,
                  color: Colors.amber,
                ),
              ),
          ],
        ),
        TextField(
          controller: comment,
          maxLength: 500,
          maxLines: 3,
          decoration: InputDecoration(
            labelText: widget.ar ? 'تعليق (اختياري)' : tr('Comment (optional)'),
          ),
        ),
      ],
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: Text(widget.ar ? 'رجوع' : tr('Back')),
      ),
      FilledButton(
        onPressed:
            () => Navigator.pop(context, {
              'rating': rating,
              'comment': comment.text.trim(),
            }),
        child: Text(widget.ar ? 'إرسال' : tr('Submit')),
      ),
    ],
  );
}

Future<String?> _textDialog(
  BuildContext context,
  String title,
  String label, {
  required bool requiredText,
  int max = 1000,
}) async {
  String value = '';
  final ar = context.read<AppProvider>().isArabic;
  final key = GlobalKey<FormState>();
  return showDialog<String>(
    context: context,
    builder:
        (c) => AlertDialog(
          title: Text(title),
          content: Form(
            key: key,
            child: TextFormField(
              onChanged: (v) => value = v,
              maxLength: max,
              maxLines: 4,
              decoration: InputDecoration(labelText: label),
              validator:
                  (v) =>
                      requiredText && (v ?? '').trim().length < 3
                          ? (ar
                              ? 'أدخل ٣ أحرف على الأقل.'
                              : tr('Please enter at least 3 characters.'))
                          : null,
            ),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(c),
              child: Text(ar ? 'رجوع' : tr('Back')),
            ),
            FilledButton(
              onPressed: () {
                if (key.currentState!.validate())
                  Navigator.pop(c, value.trim());
              },
              child: Text(ar ? 'تأكيد' : tr('Confirm')),
            ),
          ],
        ),
  );
}

class FoodHostWorkspace extends StatefulWidget {
  const FoodHostWorkspace({super.key});
  @override
  State<FoodHostWorkspace> createState() => _FoodHostWorkspaceState();
}

class _FoodHostWorkspaceState extends State<FoodHostWorkspace> {
  SupabaseClient get db => Supabase.instance.client;
  List<FoodRow> meals = [], bookings = [], reviews = [];
  bool loading = true, busy = false;
  String? error;
  bool get ar => context.read<AppProvider>().isArabic;
  String t(String en, String arabic) => ar ? arabic : tr(en);
  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (mounted)
      setState(() {
        loading = true;
        error = null;
      });
    try {
      final user = db.auth.currentUser;
      if (user == null) throw StateError('Sign in required');
      final role =
          await db
              .from('account_roles')
              .select('role')
              .eq('user_id', user.id)
              .single();
      if (role['role'] != 'organizer') {
        final cook = await HomeCookRepository.instance.of(user.id);
        if (cook?.status != 'approved' && cook?.status != 'paused') {
          throw StateError('Host access required');
        }
      }
      final m = await db
          .from('food_meals')
          .select()
          .eq('organizer_id', user.id)
          .order('starts_at');
      final b = await db
          .from('food_meal_bookings')
          .select()
          .eq('organizer_id', user.id)
          .order('created_at', ascending: false);
      final r =
          m.isEmpty
              ? <FoodRow>[]
              : await db
                  .from('food_meal_reviews')
                  .select()
                  .inFilter('meal_id', m.map((m) => m['id']).toList());
      if (mounted)
        setState(() {
          meals = m;
          bookings = b;
          reviews = r;
        });
    } catch (_) {
      if (mounted)
        setState(
          () =>
              error = t(
                'Unable to load your food workspace.',
                'تعذر تحميل مساحة الطعام.',
              ),
        );
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  Future<void> _write(Future<void> Function() action) async {
    if (busy) return;
    setState(() => busy = true);
    try {
      await action();
      if (mounted) await _load();
    } catch (e) {
      if (mounted)
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              e is PostgrestException
                  ? e.message
                  : t('Could not save changes.', 'تعذر حفظ التغييرات.'),
            ),
          ),
        );
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> _edit([FoodRow? meal]) async {
    final result = await showDialog<_MealDraft>(
      context: context,
      builder: (_) => _MealEditor(ar: ar, meal: meal),
    );
    if (result == null || !mounted) return;
    await _write(() async {
      final data = result.data;
      String? newPath;
      try {
        final image = result.image;
        if (image != null) {
          final lower = image.name.toLowerCase();
          final mime =
              lower.endsWith('.png')
                  ? 'image/png'
                  : lower.endsWith('.webp')
                  ? 'image/webp'
                  : 'image/jpeg';
          final ext =
              mime == 'image/png'
                  ? 'png'
                  : mime == 'image/webp'
                  ? 'webp'
                  : 'jpg';
          final bytes = await image.readAsBytes();
          if (bytes.length > 5242880) throw StateError('Image is too large');
          newPath =
              '${db.auth.currentUser!.id}/${DateTime.now().microsecondsSinceEpoch}.$ext';
          await db.storage
              .from('food-meal-photos')
              .uploadBinary(
                newPath,
                bytes,
                fileOptions: FileOptions(contentType: mime),
              );
          data['photo_path'] = newPath;
        }
        if (meal == null) {
          await db.from('food_meals').insert(data);
        } else {
          await db
              .from('food_meals')
              .update(data)
              .eq('id', meal['id'])
              .select()
              .single();
        }
      } catch (_) {
        if (newPath != null) {
          try {
            await db.storage.from('food-meal-photos').remove([newPath]);
          } catch (_) {}
        }
        rethrow;
      }
    });
  }

  Future<void> _decide(FoodRow booking, bool accept) async {
    String? instructions = '';
    if (accept)
      instructions = await _textDialog(
        context,
        t('Confirm reservation', 'تأكيد الحجز'),
        t(
          'Private meeting location and instructions (only visible to this guest)',
          'عنوان اللقاء وتعليمات خاصة لهذا الضيف',
        ),
        requiredText: true,
      );
    if (instructions == null || !mounted) return;
    await _write(() async {
      await db
          .from('food_meal_bookings')
          .update({
            'status': accept ? 'confirmed' : 'declined',
            'meeting_instructions': instructions,
          })
          .eq('id', booking['id'])
          .select()
          .single();
    });
  }

  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    final pending = bookings.where((b) => b['status'] == 'pending').length;
    final confirmed =
        bookings.where((b) => b['status'] == 'confirmed').toList();
    final total = confirmed.fold<double>(
      0,
      (sum, b) => sum + _price(b) * (b['party_size'] as num),
    );
    return Scaffold(
      appBar: AppBar(
        title: Text(
          t('Taste Jordan · Food host', 'تذوّق الأردن · مضيف الطعام'),
        ),
        actions: [
          IconButton(
            onPressed: loading ? null : _load,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 900),
          child: RefreshIndicator(
            onRefresh: _load,
            child: ListView(
              padding: const EdgeInsets.all(18),
              physics: const AlwaysScrollableScrollPhysics(),
              children: [
                _FoodHero(
                  title: t(
                    'Open your table to travelers',
                    'افتح مائدتك للمسافرين',
                  ),
                  subtitle: t(
                    'Create a meal, set a fair price and welcome guests after approval.',
                    'أنشئ وجبة وحدد سعراً عادلاً واستقبل الضيوف بعد الموافقة.',
                  ),
                  ar: ar,
                  icon: Icons.soup_kitchen_outlined,
                ),
                const SizedBox(height: 16),
                if (busy) const LinearProgressIndicator(),
                if (loading)
                  const Center(child: CircularProgressIndicator())
                else if (error != null)
                  _Retry(text: error!, onTap: _load)
                else ...[
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      Chip(
                        label: Text(
                          '${meals.where((m) => m['status'] == 'approved').length} ${t('published', 'منشورة')}',
                        ),
                      ),
                      Chip(label: Text('$pending ${t('requests', 'طلبات')}')),
                      Chip(
                        label: Text(
                          '${confirmed.length} ${t('confirmed', 'مؤكدة')}',
                        ),
                      ),
                      Chip(
                        label: Text(
                          '${_money(total)} ${t('confirmed booking value', 'قيمة الحجوزات المؤكدة')}',
                        ),
                      ),
                    ],
                  ),
                  Text(
                    t(
                      'Booking value is not payment collected.',
                      'قيمة الحجز ليست مبلغاً محصلاً.',
                    ),
                  ),
                  const SizedBox(height: 12),
                  FilledButton.icon(
                    style: Heritage.goldButton,
                    onPressed: busy ? null : () => _edit(),
                    icon: const Icon(Icons.add),
                    label: Text(t('Create a meal listing', 'أنشئ عرض وجبة')),
                  ),
                  const SizedBox(height: 20),
                  Text(
                    t('Your meal listings', 'وجباتك'),
                    style: Theme.of(context).textTheme.headlineSmall,
                  ),
                  if (meals.isEmpty)
                    Padding(
                      padding: const EdgeInsets.all(18),
                      child: Text(
                        t(
                          'Create your first meal. An administrator reviews it before publication.',
                          'أنشئ وجبتك الأولى. تتم مراجعتها قبل النشر.',
                        ),
                      ),
                    ),
                  for (final m in meals)
                    _MealCard(
                      meal: m,
                      ar: ar,
                      reviews:
                          reviews
                              .where((r) => r['meal_id'] == m['id'])
                              .toList(),
                      action: Wrap(
                        spacing: 8,
                        children: [
                          Chip(label: Text(_status(_s(m, 'status'), ar))),
                          if (m['status'] != 'archived')
                            TextButton(
                              onPressed: busy ? null : () => _edit(m),
                              child: Text(
                                t(
                                  'Edit & submit for review',
                                  'تعديل وإرسال للمراجعة',
                                ),
                              ),
                            ),
                          if (m['status'] != 'archived')
                            TextButton(
                              onPressed:
                                  busy
                                      ? null
                                      : () => _write(() async {
                                        await db
                                            .from('food_meals')
                                            .update({'status': 'archived'})
                                            .eq('id', m['id'])
                                            .select()
                                            .single();
                                      }),
                              child: Text(t('Archive', 'أرشفة')),
                            ),
                        ],
                      ),
                    ),
                  const SizedBox(height: 24),
                  Text(
                    t('Meal reservation requests', 'طلبات حجز الوجبات'),
                    style: Theme.of(context).textTheme.headlineSmall,
                  ),
                  if (bookings.isEmpty)
                    Padding(
                      padding: const EdgeInsets.all(18),
                      child: Text(
                        t('Requests will appear here.', 'ستظهر الطلبات هنا.'),
                      ),
                    ),
                  for (final b in bookings)
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(15),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              _s(b, 'guest_name'),
                              style: Theme.of(context).textTheme.titleLarge,
                            ),
                            Text('${b['meal_title']} · ${_date(b)}'),
                            Text(
                              '${b['party_size']} ${t('guests', 'ضيوف')} · ${_money(_price(b) * (b['party_size'] as num))} · ${_status(_s(b, 'status'), ar)}',
                            ),
                            if (b['status'] == 'confirmed')
                              Text(_s(b, 'meeting_instructions')),
                            if (b['status'] == 'pending')
                              Wrap(
                                spacing: 8,
                                children: [
                                  FilledButton(
                                    onPressed:
                                        busy ? null : () => _decide(b, true),
                                    child: Text(
                                      t(
                                        'Confirm & share meeting details',
                                        'تأكيد وإرسال تفاصيل اللقاء',
                                      ),
                                    ),
                                  ),
                                  OutlinedButton(
                                    onPressed:
                                        busy ? null : () => _decide(b, false),
                                    child: Text(t('Decline', 'رفض')),
                                  ),
                                ],
                              ),
                          ],
                        ),
                      ),
                    ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _MealDraft {
  const _MealDraft(this.data, this.image);
  final FoodRow data;
  final XFile? image;
}

class _MealEditor extends StatefulWidget {
  const _MealEditor({required this.ar, this.meal});
  final bool ar;
  final FoodRow? meal;
  @override
  State<_MealEditor> createState() => _MealEditorState();
}

class _MealEditorState extends State<_MealEditor> {
  final key = GlobalKey<FormState>();
  final fields = <String, TextEditingController>{};
  late DateTime start;
  bool safety = false;
  XFile? image;
  String? error;
  String t(String en, String ar) => widget.ar ? ar : tr(en);
  @override
  void initState() {
    super.initState();
    for (final f in [
      'title',
      'host_name',
      'city',
      'menu',
      'allergens',
      'dietary_options',
      'price_jod',
      'capacity',
    ]) {
      fields[f] = TextEditingController(
        text: widget.meal?[f]?.toString() ?? '',
      );
    }
    start =
        DateTime.tryParse(
          widget.meal?['starts_at']?.toString() ?? '',
        )?.toLocal() ??
        DateTime.now().add(const Duration(days: 1));
    if (start.isBefore(DateTime.now()))
      start = DateTime.now().add(const Duration(days: 1));
  }

  @override
  void dispose() {
    for (final f in fields.values) {
      f.dispose();
    }
    super.dispose();
  }

  Widget field(String name, String label, int min, int max, {int lines = 1}) =>
      TextFormField(
        controller: fields[name],
        maxLength: max,
        maxLines: lines,
        decoration: InputDecoration(labelText: label),
        validator:
            (v) =>
                (v ?? '').trim().length < min ? t('Required', 'مطلوب') : null,
      );
  Future<void> _date() async {
    final d = await showDatePicker(
      context: context,
      initialDate: start.isAfter(DateTime.now()) ? start : DateTime.now(),
      firstDate: DateTime.now(),
      lastDate: DateTime.now().add(const Duration(days: 730)),
    );
    if (d == null || !mounted) return;
    final time = await showTimePicker(
      context: context,
      initialTime: TimeOfDay.fromDateTime(start),
    );
    if (time != null && mounted)
      setState(
        () => start = DateTime(d.year, d.month, d.day, time.hour, time.minute),
      );
  }

  Future<void> _photo() async {
    try {
      final picked = await ImagePicker().pickImage(
        source: ImageSource.gallery,
        maxWidth: 1500,
        imageQuality: 85,
      );
      if (picked == null || !mounted) return;
      final size = await picked.length();
      if (!mounted) return;
      final name = picked.name.toLowerCase();
      if (size > 5242880 ||
          !(name.endsWith('.jpg') ||
              name.endsWith('.jpeg') ||
              name.endsWith('.png') ||
              name.endsWith('.webp'))) {
        setState(
          () =>
              error = t(
                'Use a JPG, PNG or WebP under 5 MB.',
                'اختر صورة JPG أو PNG أو WebP أقل من 5 ميجابايت.',
              ),
        );
        return;
      }
      setState(() {
        image = picked;
        error = null;
      });
    } catch (_) {
      if (mounted)
        setState(
          () => error = t('Could not select photo.', 'تعذر اختيار الصورة.'),
        );
    }
  }

  void _submit() {
    if (!key.currentState!.validate()) return;
    final price = double.tryParse(fields['price_jod']!.text);
    final capacity = int.tryParse(fields['capacity']!.text);
    if (!safety ||
        !start.isAfter(DateTime.now()) ||
        price == null ||
        !price.isFinite ||
        price <= 0 ||
        price > 500 ||
        capacity == null ||
        capacity < 1 ||
        capacity > 50) {
      setState(
        () =>
            error = t(
              'Confirm safety, choose a future date, and enter a valid price and guest capacity.',
              'أكد السلامة واختر موعداً مستقبلياً وسعراً وعدد ضيوف صالحين.',
            ),
      );
      return;
    }
    Navigator.pop(
      context,
      _MealDraft({
        for (final f in [
          'title',
          'host_name',
          'city',
          'menu',
          'allergens',
          'dietary_options',
        ])
          f: fields[f]!.text.trim(),
        'price_jod': price,
        'capacity': capacity,
        'starts_at': start.toUtc().toIso8601String(),
        'status': 'pending',
        'safety_acknowledged': true,
      }, image),
    );
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(t('Submit local meal', 'إرسال وجبة محلية')),
    content: SingleChildScrollView(
      child: Form(
        key: key,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            field('title', t('Meal title', 'اسم الوجبة'), 3, 100),
            field(
              'host_name',
              t('Public host name', 'اسم المضيف العلني'),
              2,
              80,
            ),
            field(
              'city',
              t(
                'City or area (no street address)',
                'المدينة أو المنطقة دون عنوان المنزل',
              ),
              2,
              80,
            ),
            field(
              'menu',
              t('Menu and experience', 'قائمة الطعام والتجربة'),
              5,
              2000,
              lines: 3,
            ),
            field(
              'allergens',
              t('Ingredients and allergens', 'المكونات ومسببات الحساسية'),
              3,
              1000,
              lines: 3,
            ),
            field(
              'dietary_options',
              t('Dietary options (optional)', 'خيارات غذائية (اختياري)'),
              0,
              500,
            ),
            TextFormField(
              controller: fields['price_jod'],
              decoration: InputDecoration(
                labelText: t('JOD per guest', 'دينار لكل ضيف'),
              ),
              keyboardType: const TextInputType.numberWithOptions(
                decimal: true,
              ),
              validator: (v) {
                final n = double.tryParse(v ?? '');
                return n == null || !n.isFinite || n <= 0 || n > 500
                    ? t('Enter 0.01–500 JOD', 'أدخل سعراً صالحاً')
                    : null;
              },
            ),
            TextFormField(
              controller: fields['capacity'],
              decoration: InputDecoration(
                labelText: t('Guest capacity (1–50)', 'عدد الضيوف (١–٥٠)'),
              ),
              keyboardType: TextInputType.number,
              validator: (v) {
                final n = int.tryParse(v ?? '');
                return n == null || n < 1 || n > 50
                    ? t('Enter 1–50', 'أدخل ١–٥٠')
                    : null;
              },
            ),
            const SizedBox(height: 10),
            OutlinedButton.icon(
              onPressed: _date,
              icon: const Icon(Icons.event),
              label: Text(DateFormat('d MMM y · HH:mm').format(start)),
            ),
            OutlinedButton.icon(
              onPressed: _photo,
              icon: const Icon(Icons.add_a_photo),
              label: Text(
                image == null
                    ? t(
                      'Select food photo (optional)',
                      'اختر صورة الوجبة (اختياري)',
                    )
                    : image!.name,
              ),
            ),
            Text(
              t(
                'Use your own food photo. Do not show an address or private information.',
                'استخدم صورة طعامك دون عنوان أو معلومات خاصة.',
              ),
            ),
            CheckboxListTile(
              contentPadding: EdgeInsets.zero,
              value: safety,
              onChanged: (v) => setState(() => safety = v ?? false),
              title: Text(
                t(
                  'I will follow food hygiene requirements, disclose allergens and obtain any required local permissions.',
                  'ألتزم بشروط النظافة والإفصاح عن الحساسية والحصول على التصاريح المطلوبة.',
                ),
              ),
            ),
            if (error != null)
              Text(
                error!,
                style: TextStyle(color: Theme.of(context).colorScheme.error),
              ),
            Text(
              t(
                'An administrator must approve this meal before it becomes visible. Edits require a new review.',
                'يجب موافقة الإدارة قبل النشر. التعديلات تتطلب مراجعة جديدة.',
              ),
            ),
          ],
        ),
      ),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: Text(t('Cancel', 'إلغاء')),
      ),
      FilledButton(
        onPressed: _submit,
        child: Text(t('Submit for review', 'إرسال للمراجعة')),
      ),
    ],
  );
}

class FoodReviewWorkspace extends StatefulWidget {
  const FoodReviewWorkspace({super.key});
  @override
  State<FoodReviewWorkspace> createState() => _FoodReviewWorkspaceState();
}

class _FoodReviewWorkspaceState extends State<FoodReviewWorkspace> {
  List<FoodRow> meals = [], cooks = [];
  Map<String, String> phones = {};
  bool loading = true, busy = false;
  String? error;
  SupabaseClient get db => Supabase.instance.client;
  bool get ar => context.read<AppProvider>().isArabic;
  String t(String en, String arabic) => ar ? arabic : tr(en);
  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (mounted)
      setState(() {
        loading = true;
        error = null;
      });
    try {
      final role =
          await db
              .from('account_roles')
              .select('role')
              .eq('user_id', db.auth.currentUser!.id)
              .single();
      if (role['role'] != 'admin') throw StateError('Admin required');
      final rows = await db
          .from('food_meals')
          .select()
          .inFilter('status', ['pending', 'approved'])
          .order('created_at', ascending: false);
      var applied = <FoodRow>[];
      var numbers = <String, String>{};
      try {
        applied = await db
            .from('home_cooks')
            .select()
            .inFilter('status', ['pending', 'approved', 'paused'])
            .order('created_at', ascending: false);
        if (applied.isNotEmpty) {
          final contacts = await db.from('account_contacts').select().inFilter(
            'user_id',
            [for (final c in applied) c['user_id'] as String],
          );
          numbers = {
            for (final c in contacts) _s(c, 'user_id'): _s(c, 'phone'),
          };
        }
      } catch (e) {
        // Meals can be reviewed before home cooks are switched on.
        if (!SocialRepository.notInstalled(e)) rethrow;
      }
      if (mounted)
        setState(() {
          meals = rows;
          cooks = applied;
          phones = numbers;
        });
    } catch (_) {
      if (mounted)
        setState(
          () =>
              error = t(
                'Unable to load meal submissions.',
                'تعذر تحميل طلبات الوجبات.',
              ),
        );
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  Future<void> _decideCook(FoodRow cook, String status) async {
    if (busy) return;
    setState(() => busy = true);
    try {
      await HomeCookRepository.instance.setStatus(_s(cook, 'user_id'), status);
      await _load();
    } catch (e) {
      if (mounted) socialFailure(context, e);
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<void> _decide(FoodRow meal, String status) async {
    if (busy) return;
    final ok = await showDialog<bool>(
      context: context,
      builder:
          (c) => AlertDialog(
            title: Text(
              t('Confirm moderation decision', 'تأكيد قرار المراجعة'),
            ),
            content: Text(
              status == 'approved'
                  ? t(
                    'Approve only after reviewing the host, food safety and applicable permissions.',
                    'وافق فقط بعد مراجعة المضيف والسلامة والتصاريح المطلوبة.',
                  )
                  : t(
                    'This meal will not be visible to new guests.',
                    'لن تظهر الوجبة للضيوف الجدد.',
                  ),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(c, false),
                child: Text(t('Back', 'رجوع')),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(c, true),
                child: Text(t('Confirm', 'تأكيد')),
              ),
            ],
          ),
    );
    if (ok != true || !mounted) return;
    setState(() => busy = true);
    try {
      await db
          .from('food_meals')
          .update({'status': status})
          .eq('id', meal['id'])
          .select()
          .single();
      await _load();
    } catch (e) {
      if (mounted)
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              e is PostgrestException
                  ? e.message
                  : t('Moderation failed', 'تعذرت المراجعة'),
            ),
          ),
        );
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    return Scaffold(
      appBar: AppBar(
        title: Text(t('Sellers and food hosts', 'البائعون ومضيفو الطعام')),
        actions: [
          IconButton(
            onPressed: loading ? null : _load,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 900),
          child: ListView(
            padding: const EdgeInsets.all(18),
            children: [
              Text(
                t(
                  'Review identity, food hygiene and local permissions before approval.',
                  'راجع هوية المضيف والنظافة والتصاريح قبل الموافقة.',
                ),
              ),
              if (busy) const LinearProgressIndicator(),
              if (loading)
                const Center(child: CircularProgressIndicator())
              else if (error != null)
                _Retry(text: error!, onTap: _load)
              else ...[
                const SizedBox(height: 14),
                const ShopReviewSection(),
                Text(
                  t('Home cooks', 'الطهاة المحليون'),
                  style: Theme.of(context).textTheme.headlineSmall,
                ),
                if (cooks.isEmpty)
                  Text(t('No cooks have applied.', 'لا طلبات من طهاة.')),
                for (final c in cooks)
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(14),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            '${c['display_name']} · ${HomeCook.fromJson(c).place(ar)}',
                            style: Theme.of(context).textTheme.titleLarge,
                          ),
                          SelectableText(
                            '${t('Phone', 'الهاتف')}: ${phones[_s(c, 'user_id')] ?? '–'}',
                          ),
                          Text(_s(c, 'specialties')),
                          Text(_s(c, 'about')),
                          Text(
                            '${t('Status', 'الحالة')}: ${_s(c, 'status') == 'paused' ? t('Paused by the cook', 'أوقفه الطاهي') : _status(_s(c, 'status'), ar)}',
                          ),
                          Wrap(
                            spacing: 8,
                            children: [
                              if (c['status'] == 'pending')
                                FilledButton(
                                  onPressed:
                                      busy
                                          ? null
                                          : () => _decideCook(c, 'approved'),
                                  child: Text(t('Approve', 'موافقة')),
                                ),
                              OutlinedButton(
                                onPressed:
                                    busy
                                        ? null
                                        : () => _decideCook(c, 'rejected'),
                                child: Text(
                                  c['status'] == 'pending'
                                      ? t('Reject', 'رفض')
                                      : t('Remove', 'إزالة'),
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ),
                const SizedBox(height: 18),
                Text(
                  t('Meals', 'الوجبات'),
                  style: Theme.of(context).textTheme.headlineSmall,
                ),
                if (meals.isEmpty)
                  Padding(
                    padding: const EdgeInsets.all(20),
                    child: Text(
                      t('No meal submissions.', 'لا توجد طلبات وجبات.'),
                    ),
                  ),
                for (final meal in meals)
                  _MealCard(
                    meal: meal,
                    ar: ar,
                    action: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        SelectableText(
                          '${t('Organizer account', 'حساب المنظم')}: ${meal['organizer_id']}',
                        ),
                        Text(
                          t(
                            'Host acknowledged hygiene and permissions.',
                            'أقر المضيف بالتزام النظافة والتصاريح.',
                          ),
                        ),
                        Wrap(
                          spacing: 8,
                          children:
                              meal['status'] == 'pending'
                                  ? [
                                    FilledButton(
                                      onPressed:
                                          busy
                                              ? null
                                              : () => _decide(meal, 'approved'),
                                      child: Text(t('Approve', 'موافقة')),
                                    ),
                                    OutlinedButton(
                                      onPressed:
                                          busy
                                              ? null
                                              : () => _decide(meal, 'rejected'),
                                      child: Text(t('Reject', 'رفض')),
                                    ),
                                  ]
                                  : [
                                    OutlinedButton(
                                      onPressed:
                                          busy
                                              ? null
                                              : () => _decide(meal, 'archived'),
                                      child: Text(
                                        t('Remove listing', 'إزالة العرض'),
                                      ),
                                    ),
                                  ],
                        ),
                      ],
                    ),
                  ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
