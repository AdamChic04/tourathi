import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/phone_number.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/widgets/heritage_design.dart';
import '../../data/food/restaurant_directory.dart';
import '../social/photo_source.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';
import 'restaurants_tab.dart';
import 'taste_jordan_screen.dart';

/// A local person who cooks for guests at home.
class HomeCook {
  const HomeCook({
    required this.userId,
    required this.name,
    required this.governorate,
    required this.about,
    required this.specialties,
    required this.status,
    this.area = '',
    this.languages = '',
    this.phone,
    this.photoPath,
  });
  final String userId, name, governorate, area, about, specialties, languages;
  final String status;

  /// Only when the cook chose to show it, and only to signed-in guests.
  final String? phone, photoPath;

  factory HomeCook.fromJson(Map<String, dynamic> j) => HomeCook(
    userId: j['user_id'] as String,
    name: j['display_name'] as String? ?? '',
    governorate: j['governorate'] as String? ?? '',
    area: j['area'] as String? ?? '',
    about: j['about'] as String? ?? '',
    specialties: j['specialties'] as String? ?? '',
    languages: j['languages'] as String? ?? '',
    phone: j['public_phone'] as String?,
    photoPath: j['photo_path'] as String?,
    status: j['status'] as String? ?? 'pending',
  );

  String place(bool ar) => [
    if (area.isNotEmpty) area,
    areaName(governorate, ar),
  ].join(ar ? '، ' : ', ');
}

class HomeCookRepository {
  HomeCookRepository._();
  static final instance = HomeCookRepository._();
  static const _open =
      'user_id,display_name,governorate,area,about,specialties,languages,photo_path,status';

  SupabaseClient get _db => Supabase.instance.client;
  // Without an account the phone column may not even be asked for.
  String get _columns => SignInGate.signedIn ? '$_open,public_phone' : _open;

  Future<List<HomeCook>> approved() async {
    final rows = await _db
        .from('home_cooks')
        .select(_columns)
        .eq('status', 'approved')
        .order('created_at', ascending: false)
        .limit(200);
    return rows.map(HomeCook.fromJson).toList();
  }

  Future<HomeCook?> of(String userId) async {
    final row =
        await _db
            .from('home_cooks')
            .select(_columns)
            .eq('user_id', userId)
            .maybeSingle();
    return row == null ? null : HomeCook.fromJson(row);
  }

  /// Numbers of the cooks who chose to show them.
  Future<Map<String, String>> phonesOf(Iterable<String> userIds) async {
    final rows = await _db
        .from('home_cooks')
        .select('user_id,public_phone')
        .inFilter('user_id', userIds.toList());
    return {
      for (final r in rows)
        if (r['public_phone'] case final String phone)
          r['user_id'] as String: phone,
    };
  }

  Future<List<Map<String, dynamic>>> mealsOf(String userId) => _db
      .from('food_meals')
      .select()
      .eq('organizer_id', userId)
      .eq('status', 'approved')
      .gt('starts_at', DateTime.now().toUtc().toIso8601String())
      .order('starts_at');

  Future<void> save({
    required HomeCook? before,
    required Map<String, dynamic> data,
    required String phone,
    PickedPhoto? photo,
  }) async {
    final me = SocialRepository.instance.myId!;
    await SocialRepository.instance.setPhone(phone);
    if (before == null) {
      await _db.from('home_cooks').insert({...data, 'user_id': me});
    } else {
      await _db
          .from('home_cooks')
          .update({
            ...data,
            // Someone who was refused may correct the form and ask again.
            if (before.status == 'rejected') 'status': 'pending',
          })
          .eq('user_id', me)
          .select('user_id')
          .single();
    }
    if (photo != null) {
      final path =
          '$me/cook-${DateTime.now().microsecondsSinceEpoch}.${photo.mime.split('/').last}';
      await _db.storage
          .from('food-meal-photos')
          .uploadBinary(
            path,
            photo.bytes,
            fileOptions: FileOptions(contentType: photo.mime),
          );
      await _db
          .from('home_cooks')
          .update({'photo_path': path})
          .eq('user_id', me)
          .select('user_id')
          .single();
    }
  }

  Future<void> setStatus(String userId, String status) =>
      _db
          .from('home_cooks')
          .update({'status': status})
          .eq('user_id', userId)
          .select('user_id')
          .single();
}

Widget _cookPhoto(HomeCook cook) =>
    cook.photoPath == null
        ? const ColoredBox(
          color: Heritage.panel,
          child: Center(
            child: Icon(
              Icons.soup_kitchen_outlined,
              size: 46,
              color: Heritage.gold,
            ),
          ),
        )
        : PrivatePhoto(bucket: 'food-meal-photos', path: cook.photoPath!);

/// "Eat with locals": the cooks, and the way to become one.
class HomeCooksSection extends StatefulWidget {
  const HomeCooksSection({super.key, required this.query});
  final String query;
  @override
  State<HomeCooksSection> createState() => _HomeCooksSectionState();
}

class _HomeCooksSectionState extends State<HomeCooksSection> {
  late Future<List<HomeCook>> _cooks = HomeCookRepository.instance.approved();

  Future<void> _register() async {
    if (!await SignInGate.require(
          context,
          en: 'Create an account to cook for guests',
          ar: 'أنشئ حسابًا لتطبخ للضيوف',
        ) ||
        !mounted) {
      return;
    }
    await context.push('/home-cook');
    if (mounted) {
      setState(() {
        _cooks = HomeCookRepository.instance.approved();
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const SizedBox(height: 16),
        Container(
          width: double.infinity,
          padding: const EdgeInsets.all(18),
          decoration: tone.panelDecoration(),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                ar ? 'هل تطبخ في بيتك؟' : tr('Do you cook at home?'),
                style: tone.heading(ar, 21),
              ),
              const SizedBox(height: 6),
              Text(
                ar
                    ? 'استقبل المسافرين على مائدتك. أنت تختار الأيام والسعر وعدد الضيوف.'
                    : tr(
                      'Welcome travelers to your table. You choose the days, the price and how many guests.',
                    ),
                style: tone.body.copyWith(fontSize: 14),
              ),
              const SizedBox(height: 12),
              FilledButton.icon(
                key: const Key('become_cook'),
                onPressed: _register,
                icon: const Icon(Icons.soup_kitchen_outlined),
                label: Text(
                  ar ? 'سجّل كطاهٍ محلي' : tr('Register as a home cook'),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 20),
        Text(
          ar ? 'طهاة من أهل البلد' : tr('Local cooks'),
          style: Theme.of(context).textTheme.headlineSmall,
        ),
        const SizedBox(height: 8),
        FutureBuilder<List<HomeCook>>(
          future: _cooks,
          builder: (context, s) {
            if (s.hasError) {
              return Text(
                SocialRepository.notInstalled(s.error!)
                    ? (ar
                        ? 'تسجيل الطهاة لم يُفعّل بعد.'
                        : tr('Home cooks are not switched on yet.'))
                    : (ar
                        ? 'تعذر تحميل الطهاة. اسحب للتحديث.'
                        : tr(
                          'Could not load the cooks. Pull down to refresh.',
                        )),
              );
            }
            if (!s.hasData) return const LinearProgressIndicator();
            final q = widget.query.trim().toLowerCase();
            final cooks =
                s.data!
                    .where(
                      (c) =>
                          '${c.name} ${c.place(false)} ${c.place(true)} ${c.specialties}'
                              .toLowerCase()
                              .contains(q),
                    )
                    .toList();
            if (cooks.isEmpty) {
              return Text(
                q.isEmpty
                    ? (ar
                        ? 'لم ينضم أحد بعد. كن أول من يستقبل الضيوف.'
                        : tr(
                          'Nobody has joined yet. Be the first to welcome guests.',
                        ))
                    : (ar ? 'لا يوجد طاهٍ مطابق.' : tr('No matching cook.')),
              );
            }
            return Column(
              children: [
                for (final c in cooks)
                  Card(
                    margin: const EdgeInsets.only(bottom: 12),
                    clipBehavior: Clip.antiAlias,
                    child: InkWell(
                      onTap:
                          () => Navigator.of(context).push(
                            MaterialPageRoute(
                              builder: (_) => HomeCookScreen(cook: c),
                            ),
                          ),
                      child: Row(
                        children: [
                          SizedBox(
                            width: 104,
                            height: 118,
                            child: _cookPhoto(c),
                          ),
                          Expanded(
                            child: Padding(
                              padding: const EdgeInsets.all(14),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    c.name,
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                    style: Theme.of(context)
                                        .textTheme
                                        .titleMedium
                                        ?.copyWith(fontWeight: FontWeight.w700),
                                  ),
                                  Text(
                                    c.place(ar),
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                    style: TextStyle(color: tone.accent),
                                  ),
                                  const SizedBox(height: 4),
                                  Text(
                                    c.specialties,
                                    maxLines: 2,
                                    overflow: TextOverflow.ellipsis,
                                  ),
                                ],
                              ),
                            ),
                          ),
                          const Icon(Icons.chevron_right_rounded),
                          const SizedBox(width: 8),
                        ],
                      ),
                    ),
                  ),
              ],
            );
          },
        ),
        const SizedBox(height: 22),
      ],
    );
  }
}

/// One cook: who they are, what they cook, how to reach them, next meals.
class HomeCookScreen extends StatelessWidget {
  const HomeCookScreen({super.key, required this.cook});
  final HomeCook cook;

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final tone = HeritageTone.of(context);
    final mine = cook.userId == SignInGate.userId;
    return Scaffold(
      appBar: AppBar(
        title: Text(cook.name),
        actions: [
          if (!mine && SignInGate.signedIn)
            IconButton(
              tooltip: ar ? 'إبلاغ' : tr('Report'),
              onPressed: () => reportContent(context, 'home_cook', cook.userId),
              icon: const Icon(Icons.flag_outlined),
            ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 680),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(18, 8, 18, 34),
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(24),
                child: SizedBox(height: 240, child: _cookPhoto(cook)),
              ),
              const SizedBox(height: 16),
              Text(cook.name, style: tone.heading(ar, 27)),
              Text(cook.place(ar), style: TextStyle(color: tone.accent)),
              const SizedBox(height: 12),
              Text(cook.about, style: const TextStyle(height: 1.45)),
              const SizedBox(height: 14),
              for (final (icon, label, value) in [
                (
                  Icons.restaurant_menu_rounded,
                  ar ? 'يشتهر بـ' : tr('Known for'),
                  cook.specialties,
                ),
                (
                  Icons.translate_rounded,
                  ar ? 'اللغات' : tr('Languages'),
                  cook.languages,
                ),
              ])
                if (value.isNotEmpty)
                  ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: Icon(icon, color: tone.accent),
                    title: Text(label),
                    subtitle: Text(value),
                  ),
              if (!mine) ...[
                const SizedBox(height: 6),
                FilledButton.icon(
                  onPressed: () async {
                    if (await SignInGate.require(
                          context,
                          en: 'Create an account to write to ${cook.name}',
                          ar: 'أنشئ حسابًا لمراسلة ${cook.name}',
                        ) &&
                        context.mounted) {
                      context.push('/chat/${cook.userId}');
                    }
                  },
                  icon: const Icon(Icons.send_outlined),
                  label: Text(
                    ar ? 'راسل لترتيب وجبة' : tr('Message to arrange a meal'),
                  ),
                ),
                if (cook.phone case final phone?)
                  Row(
                    children: [
                      Expanded(
                        child: TextButton.icon(
                          onPressed:
                              () => openLink(
                                context,
                                Uri(scheme: 'tel', path: phone),
                              ),
                          icon: const Icon(Icons.call_outlined),
                          label: Text(ar ? 'اتصال' : tr('Call')),
                        ),
                      ),
                      Expanded(
                        child: TextButton.icon(
                          onPressed:
                              () => openLink(
                                context,
                                whatsAppLink(
                                  phone,
                                  ar
                                      ? 'مرحبًا ${cook.name}، وجدتك في تراثي. أود حجز وجبة يوم: '
                                      : tr(
                                        'Hi {0}, I found you on TouRathi. I would like to book a meal on: ',
                                        [cook.name],
                                      ),
                                ),
                              ),
                          icon: const Icon(Icons.chat_outlined),
                          label: const Text('WhatsApp'),
                        ),
                      ),
                    ],
                  ),
              ],
              const SizedBox(height: 22),
              Text(
                ar ? 'الوجبات القادمة' : tr('Next meals'),
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 6),
              FutureBuilder<List<Map<String, dynamic>>>(
                future: HomeCookRepository.instance.mealsOf(cook.userId),
                builder: (context, s) {
                  if (s.connectionState != ConnectionState.done) {
                    return const LinearProgressIndicator();
                  }
                  final meals = s.data ?? const [];
                  if (meals.isEmpty) {
                    return Text(
                      ar
                          ? 'لا مواعيد منشورة الآن. راسل الطاهي لاقتراح يوم يناسبك.'
                          : tr(
                            'No dates published right now. Write to suggest a day that suits you.',
                          ),
                    );
                  }
                  return Column(
                    children: [
                      for (final m in meals) MealListing(meal: m, ar: ar),
                      const SizedBox(height: 6),
                      OutlinedButton(
                        onPressed: () => context.push('/food?tab=locals'),
                        child: Text(ar ? 'احجز مقعدًا' : tr('Reserve a seat')),
                      ),
                    ],
                  );
                },
              ),
              const SizedBox(height: 18),
              Text(
                ar
                    ? 'اتفق على السعر والمكونات والحساسية قبل الزيارة. الدفع مباشرة للطاهي.'
                    : tr(
                      'Agree on the price, ingredients and allergies before you visit. You pay the cook directly.',
                    ),
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
      ),
    );
  }
}

/// Registering as a home cook, seeing the answer, and changing the details.
class HomeCookFormScreen extends StatefulWidget {
  const HomeCookFormScreen({super.key});
  @override
  State<HomeCookFormScreen> createState() => _HomeCookFormScreenState();
}

class _HomeCookFormScreenState extends State<HomeCookFormScreen> {
  final _form = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _area = TextEditingController();
  final _about = TextEditingController();
  final _food = TextEditingController();
  final _languages = TextEditingController();
  final _phone = TextEditingController();
  HomeCook? _cook;
  PickedPhoto? _photo;
  String? _governorate;
  bool _show = false, _safe = false, _busy = true;
  Object? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    for (final c in [_name, _area, _about, _food, _languages, _phone]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _load() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final social = SocialRepository.instance;
      final me = social.myId!;
      final cook = await HomeCookRepository.instance.of(me);
      final phone = await social.myPhone();
      final profile = await social.profile(me);
      if (!mounted) return;
      setState(() {
        _cook = cook;
        _phone.text = phone ?? '';
        _name.text = cook?.name ?? profile?.displayName ?? '';
        if (cook != null) {
          _governorate = cook.governorate;
          _area.text = cook.area;
          _about.text = cook.about;
          _food.text = cook.specialties;
          _languages.text = cook.languages;
          _show = cook.phone != null;
          _safe = true;
        }
      });
    } catch (e) {
      if (mounted) setState(() => _error = e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _save() async {
    final ar = context.read<AppProvider>().isArabic;
    if (!(_form.currentState?.validate() ?? false)) return;
    if (!_safe) {
      showNotice(
        context,
        'Confirm the food safety line first.',
        'أكد بند سلامة الطعام أولًا.',
      );
      return;
    }
    setState(() => _busy = true);
    final phone = normalizePhone(_phone.text)!;
    final first = _cook == null;
    try {
      await HomeCookRepository.instance.save(
        before: _cook,
        phone: phone,
        photo: _photo,
        data: {
          'display_name': _name.text.trim(),
          'governorate': _governorate,
          'area': _area.text.trim(),
          'about': _about.text.trim(),
          'specialties': _food.text.trim(),
          'languages': _languages.text.trim(),
          'public_phone': _show ? phone : null,
          'safety_acknowledged': true,
        },
      );
      _photo = null;
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            first
                ? (ar
                    ? 'وصل طلبك. سيراجعه فريق تراثي.'
                    : tr('We received it. The TouRathi team will review it.'))
                : (ar ? 'تم الحفظ.' : tr('Saved.')),
          ),
        ),
      );
      await _load();
    } catch (e) {
      if (mounted) {
        setState(() => _busy = false);
        socialFailure(context, e);
      }
    }
  }

  Future<void> _pause(bool pause) async {
    setState(() => _busy = true);
    try {
      await HomeCookRepository.instance.setStatus(
        _cook!.userId,
        pause ? 'paused' : 'approved',
      );
      await _load();
    } catch (e) {
      if (mounted) {
        setState(() => _busy = false);
        socialFailure(context, e);
      }
    }
  }

  Widget _status(bool ar) {
    final cook = _cook!;
    final (icon, title, detail) = switch (cook.status) {
      'approved' => (
        Icons.verified_outlined,
        ar ? 'أنت ظاهر للضيوف' : tr('Guests can see you'),
        ar
            ? 'أضف وجبة بموعد وسعر، أو اتفق مع الضيوف في المحادثات.'
            : tr(
              'Add a meal with a date and price, or arrange one in your chats.',
            ),
      ),
      'paused' => (
        Icons.pause_circle_outline_rounded,
        ar ? 'متوقف مؤقتًا' : tr('Paused'),
        ar ? 'لا يظهر ملفك للضيوف.' : tr('Guests do not see your page.'),
      ),
      'rejected' => (
        Icons.error_outline_rounded,
        ar ? 'لم تتم الموافقة' : tr('Not approved'),
        ar
            ? 'راجع معلوماتك ثم أرسلها مجددًا.'
            : tr('Check your details below and send them again.'),
      ),
      _ => (
        Icons.hourglass_top_rounded,
        ar ? 'قيد المراجعة' : tr('Waiting for review'),
        ar
            ? 'يراجع فريق تراثي طلبك قبل ظهوره للضيوف.'
            : tr('The TouRathi team checks every cook before guests see them.'),
      ),
    };
    final host = cook.status == 'approved' || cook.status == 'paused';
    return Card(
      margin: const EdgeInsets.only(bottom: 18),
      child: Padding(
        padding: const EdgeInsets.all(8),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            ListTile(
              leading: Icon(icon, color: HeritageTone.of(context).accent),
              title: Text(title),
              subtitle: Text(detail),
            ),
            if (host)
              Wrap(
                spacing: 8,
                children: [
                  FilledButton(
                    key: const Key('cook_meals'),
                    onPressed:
                        () => Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const FoodHostWorkspace(),
                          ),
                        ),
                    child: Text(
                      ar ? 'وجباتي وحجوزاتي' : tr('My meals and bookings'),
                    ),
                  ),
                  TextButton(
                    onPressed:
                        _busy ? null : () => _pause(cook.status == 'approved'),
                    child: Text(
                      cook.status == 'approved'
                          ? (ar ? 'إيقاف مؤقت' : tr('Pause'))
                          : (ar ? 'الظهور مجددًا' : tr('Show me again')),
                    ),
                  ),
                ],
              ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    String? need(String? v, int min) =>
        (v ?? '').trim().length < min
            ? (ar ? 'أضف تفاصيل أكثر' : tr('Please add a little more'))
            : null;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context, to: '/food'),
        title: Text(ar ? 'اطبخ للضيوف' : tr('Cook for guests')),
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 560),
          child:
              _error != null
                  ? SingleChildScrollView(
                    child: SocialRetry(error: _error!, onRetry: _load),
                  )
                  : Form(
                    key: _form,
                    child: ListView(
                      padding: const EdgeInsets.fromLTRB(20, 10, 20, 36),
                      children: [
                        if (_busy) const LinearProgressIndicator(),
                        if (_cook != null) _status(ar),
                        Text(
                          ar ? 'عنك وعن طعامك' : tr('About you and your food'),
                          style: HeritageTone.of(context).heading(ar, 22),
                        ),
                        const SizedBox(height: 14),
                        TextFormField(
                          key: const Key('cook_name'),
                          controller: _name,
                          maxLength: 80,
                          decoration: InputDecoration(
                            labelText:
                                ar
                                    ? 'الاسم الذي يراه الضيوف'
                                    : tr('Name guests will see'),
                          ),
                          validator: (v) => need(v, 2),
                        ),
                        const SizedBox(height: 12),
                        TextFormField(
                          key: const Key('cook_phone'),
                          controller: _phone,
                          keyboardType: TextInputType.phone,
                          textDirection: TextDirection.ltr,
                          decoration: InputDecoration(
                            labelText: ar ? 'رقم الهاتف' : tr('Phone number'),
                            hintText: '0791234567',
                          ),
                          validator:
                              (v) =>
                                  normalizePhone(v ?? '') == null
                                      ? (ar
                                          ? 'أدخل رقمًا صحيحًا، مثل 0791234567'
                                          : tr(
                                            'Enter a valid number, such as 0791234567',
                                          ))
                                      : null,
                        ),
                        SwitchListTile(
                          contentPadding: EdgeInsets.zero,
                          value: _show,
                          onChanged: (v) => setState(() => _show = v),
                          title: Text(
                            ar
                                ? 'إظهار رقمي للضيوف'
                                : tr('Show my number to guests'),
                          ),
                          subtitle: Text(
                            ar
                                ? 'للاتصال وواتساب. إن أوقفته فلن يراه إلا فريق تراثي.'
                                : tr(
                                  'For calls and WhatsApp. When off, only the TouRathi team sees it.',
                                ),
                          ),
                        ),
                        const SizedBox(height: 8),
                        DropdownButtonFormField<String>(
                          key: ValueKey('governorate_$_governorate'),
                          initialValue: _governorate,
                          isExpanded: true,
                          decoration: InputDecoration(
                            labelText: ar ? 'المحافظة' : tr('Governorate'),
                          ),
                          items: [
                            for (final a in jordanAreas)
                              DropdownMenuItem(
                                value: a.$1,
                                child: Text(areaName(a.$1, ar)),
                              ),
                          ],
                          onChanged: (v) => _governorate = v,
                          validator:
                              (v) =>
                                  v == null
                                      ? (ar ? 'اختر محافظة' : tr('Choose one'))
                                      : null,
                        ),
                        const SizedBox(height: 14),
                        TextFormField(
                          controller: _area,
                          maxLength: 80,
                          decoration: InputDecoration(
                            labelText:
                                ar
                                    ? 'الحي أو القرية (اختياري)'
                                    : tr('Neighbourhood or village (optional)'),
                            helperText:
                                ar
                                    ? 'لا تكتب عنوان بيتك. ترسله للضيف بعد التأكيد.'
                                    : tr(
                                      'Not your address. You send that to a guest after confirming.',
                                    ),
                            helperMaxLines: 2,
                          ),
                        ),
                        const SizedBox(height: 16),
                        TextFormField(
                          key: const Key('cook_food'),
                          controller: _food,
                          maxLength: 300,
                          minLines: 1,
                          maxLines: 3,
                          decoration: InputDecoration(
                            labelText:
                                ar ? 'ماذا تطبخ؟' : tr('What do you cook?'),
                            hintText:
                                ar
                                    ? 'منسف، مقلوبة، ورق عنب…'
                                    : tr(
                                      'Mansaf, maqluba, stuffed vine leaves…',
                                    ),
                          ),
                          validator: (v) => need(v, 3),
                        ),
                        const SizedBox(height: 12),
                        TextFormField(
                          key: const Key('cook_about'),
                          controller: _about,
                          maxLength: 600,
                          minLines: 3,
                          maxLines: 7,
                          decoration: InputDecoration(
                            labelText:
                                ar
                                    ? 'عرّف الضيوف بنفسك'
                                    : tr('Introduce yourself to guests'),
                          ),
                          validator: (v) => need(v, 20),
                        ),
                        const SizedBox(height: 12),
                        TextFormField(
                          controller: _languages,
                          maxLength: 120,
                          decoration: InputDecoration(
                            labelText:
                                ar
                                    ? 'اللغات التي تتحدثها (اختياري)'
                                    : tr('Languages you speak (optional)'),
                          ),
                        ),
                        const SizedBox(height: 10),
                        OutlinedButton.icon(
                          onPressed:
                              _busy
                                  ? null
                                  : () async {
                                    final photo = await choosePhoto(
                                      context,
                                      maxSide: 1400,
                                    );
                                    if (photo != null && mounted) {
                                      setState(() => _photo = photo);
                                    }
                                  },
                          icon: const Icon(Icons.add_a_photo_outlined),
                          label: Text(
                            _photo != null || _cook?.photoPath != null
                                ? (ar ? 'تغيير الصورة' : tr('Change photo'))
                                : (ar
                                    ? 'صورة لك أو لطعامك'
                                    : tr('A photo of you or your food')),
                          ),
                        ),
                        if (_photo != null)
                          Padding(
                            padding: const EdgeInsets.only(top: 10),
                            child: ClipRRect(
                              borderRadius: BorderRadius.circular(18),
                              child: Image.memory(
                                _photo!.bytes,
                                height: 180,
                                width: double.infinity,
                                fit: BoxFit.cover,
                              ),
                            ),
                          ),
                        CheckboxListTile(
                          key: const Key('cook_safety'),
                          contentPadding: EdgeInsets.zero,
                          controlAffinity: ListTileControlAffinity.leading,
                          value: _safe,
                          onChanged: (v) => setState(() => _safe = v ?? false),
                          title: Text(
                            ar
                                ? 'ألتزم بنظافة الطعام، وأخبر الضيوف بمسببات الحساسية، ولدي أي تصاريح مطلوبة.'
                                : tr(
                                  'I keep food safe and clean, tell guests about allergens, and have any permits I need.',
                                ),
                          ),
                        ),
                        const SizedBox(height: 12),
                        FilledButton(
                          key: const Key('cook_send'),
                          onPressed: _busy ? null : _save,
                          child: Text(
                            _cook == null || _cook!.status == 'rejected'
                                ? (ar ? 'إرسال الطلب' : tr('Send for review'))
                                : (ar ? 'حفظ' : tr('Save')),
                          ),
                        ),
                      ],
                    ),
                  ),
        ),
      ),
    );
  }
}
