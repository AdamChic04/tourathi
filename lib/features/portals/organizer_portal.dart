import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/widgets/workspace_frame.dart';
import 'marketplace_workspace.dart';
import 'booking_services.dart';
import 'vendor_insights.dart';
import '../food/taste_jordan_screen.dart';
import '../../core/phone_number.dart';

class OrganizerPortal extends StatefulWidget {
  const OrganizerPortal({super.key});
  @override
  State<OrganizerPortal> createState() => _OrganizerPortalState();
}

class _OrganizerPortalState extends State<OrganizerPortal> {
  final _db = Supabase.instance.client;
  List<Map<String, dynamic>> _events = [], _bookings = [];
  int? _orders;
  String? _avatarUrl;
  String _name = '';
  bool _loading = true, _working = false;
  String? _error;
  int _tab = 0;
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
        _loading = true;
        _error = null;
      });
    try {
      final user = _db.auth.currentUser;
      if (user == null) throw StateError('Sign in required');
      final name = user.userMetadata?['full_name']?.toString().trim() ?? '';
      if (mounted) setState(() => _name = name);
      final path = user.userMetadata?['avatar_path'];
      if (path is String && path.startsWith('${user.id}/')) {
        try {
          final url = await _db.storage
              .from('profile-avatars')
              .createSignedUrl(path, 3600);
          if (mounted) setState(() => _avatarUrl = url);
        } catch (_) {}
      }
      final events = await _db
          .from('organizer_events')
          .select()
          .eq('organizer_id', user.id)
          .order('starts_at');
      final ids = events.map((e) => e['id'] as String).toList();
      final bookings =
          ids.isEmpty
              ? <Map<String, dynamic>>[]
              : await _db
                  .from('organizer_bookings')
                  .select()
                  .inFilter('event_id', ids)
                  .order('created_at', ascending: false);
      if (mounted)
        setState(() {
          _events = events;
          _bookings = bookings;
        });
      try {
        final rows = await _db
            .from('marketplace_orders')
            .select('id')
            .eq('organizer_id', user.id);
        if (mounted) setState(() => _orders = rows.length);
      } catch (_) {
        if (mounted) setState(() => _orders = null);
      }
    } catch (_) {
      if (mounted)
        setState(
          () =>
              _error = t(
                'Unable to load workspace.',
                'تعذر تحميل مساحة العمل.',
              ),
        );
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _write(Future<void> Function() action) async {
    if (_working) return;
    setState(() => _working = true);
    try {
      await action();
      await _load();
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
      if (mounted) setState(() => _working = false);
    }
  }

  Future<void> _edit([
    Map<String, dynamic>? event,
    String initialKind = 'trip',
  ]) async {
    final result = await showDialog<Map<String, dynamic>>(
      context: context,
      builder:
          (_) =>
              _EventEditor(event: event, arabic: ar, initialKind: initialKind),
    );
    if (result == null || !mounted) return;
    await _write(() async {
      if (event == null) {
        await _db.from('organizer_events').insert(result);
      } else {
        await _db
            .from('organizer_events')
            .update(result)
            .eq('id', event['id'])
            .select()
            .single();
      }
    });
  }

  Future<void> _status(Map<String, dynamic> event, String status) async {
    final ok = await showDialog<bool>(
      context: context,
      builder:
          (c) => AlertDialog(
            title: Text(
              status == 'cancelled'
                  ? t('Cancel this event?', 'إلغاء الفعالية؟')
                  : t('Publish this event?', 'نشر الفعالية؟'),
            ),
            content: Text(
              status == 'cancelled'
                  ? t(
                    'Existing booking records will be retained.',
                    'سيتم الاحتفاظ بسجلات الحجوزات.',
                  )
                  : t(
                    'Tourists will be able to request reservations.',
                    'يمكن للسياح طلب الحجوزات.',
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
    if (ok == true && mounted)
      await _write(() async {
        await _db
            .from('organizer_events')
            .update({'status': status})
            .eq('id', event['id'])
            .select()
            .single();
      });
  }

  String _title(dynamic id) =>
      _events
          .where((e) => e['id'] == id)
          .map((e) => e['title'] as String)
          .firstOrNull ??
      'Event';
  String _date(dynamic date) =>
      DateTime.tryParse(
        date.toString(),
      )?.toLocal().toString().substring(0, 16) ??
      '';
  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    final pending = _bookings.where((b) => b['status'] == 'pending').length;
    final confirmed = _bookings.where((b) => b['status'] == 'confirmed').length;
    final live = _events.where((e) => e['status'] == 'published').length;
    final items = _items;
    return Theme(
      data: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: Heritage.gold,
          brightness: Brightness.dark,
        ).copyWith(
          primary: Heritage.gold,
          onPrimary: Heritage.deep,
          surface: Heritage.panel,
          onSurface: Heritage.cream,
        ),
        scaffoldBackgroundColor: Heritage.deep,
      ),
      child: WorkspaceFrame(
        title: items[_tab].$2,
        administration: t('Organizer workspace', 'بوابة المنظم'),
        refreshLabel: t('Refresh', 'تحديث'),
        loading: _loading,
        onRefresh: _load,
        section: _tab,
        sidebar: (close) => _navigation(close),
        floatingActionButton:
            _tab == 1
                ? FloatingActionButton.extended(
                  onPressed: _working ? null : () => _edit(),
                  icon: const Icon(Icons.add),
                  label: Text(t('New event', 'فعالية جديدة')),
                )
                : null,
        content: Builder(
          builder:
              (themedContext) =>
                  _content(pending, confirmed, live, themedContext),
        ),
      ),
    );
  }

  List<(IconData, String)> get _items => [
    (Icons.dashboard_outlined, t('Home', 'الرئيسية')),
    (Icons.event_outlined, t('Events', 'الفعاليات')),
    (Icons.people_outline, t('Bookings', 'الحجوزات')),
    (Icons.settings_outlined, t('Account', 'الحساب')),
    (Icons.storefront, t('Market', 'السوق')),
  ];

  Widget _navigation(VoidCallback? close) => SizedBox(
    width: 244,
    child: Material(
      color: Heritage.forest,
      child: SafeArea(
        child: ListView(
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 22),
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(10, 0, 10, 22),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('TouRathi', style: Heritage.heading(false, 27)),
                  const SizedBox(height: 4),
                  Text(
                    t('ORGANIZER PORTAL', 'بوابة المنظم'),
                    style: Heritage.label,
                  ),
                ],
              ),
            ),
            for (var i = 0; i < _items.length; i++)
              Padding(
                padding: const EdgeInsets.only(bottom: 5),
                child: Semantics(
                  selected: _tab == i,
                  child: ListTile(
                    selected: _tab == i,
                    selectedTileColor: Heritage.gold.withValues(alpha: .16),
                    selectedColor: Heritage.gold,
                    textColor: Heritage.cream,
                    iconColor: Heritage.gold,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(14),
                    ),
                    leading: Icon(_items[i].$1),
                    title: Text(
                      _items[i].$2,
                      style: const TextStyle(fontWeight: FontWeight.w600),
                    ),
                    onTap: () {
                      close?.call();
                      if (_tab != i) setState(() => _tab = i);
                    },
                  ),
                ),
              ),
          ],
        ),
      ),
    ),
  );

  Widget _content(int pending, int confirmed, int live, BuildContext context) =>
      _loading
          ? const Center(child: CircularProgressIndicator(color: Heritage.gold))
          : _error != null
          ? Center(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(_error!, style: _tab == 0 ? Heritage.body : null),
                TextButton(
                  onPressed: _load,
                  child: Text(t('Retry', 'إعادة المحاولة')),
                ),
              ],
            ),
          )
          : RefreshIndicator(
            onRefresh: _load,
            child: ListView(
              padding: const EdgeInsets.all(16),
              physics: const AlwaysScrollableScrollPhysics(),
              children: [
                if (_working) const LinearProgressIndicator(),
                if (_tab == 0) ...[
                  Row(
                    children: [
                      const Icon(
                        Icons.account_balance_outlined,
                        color: Heritage.gold,
                        size: 33,
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'TouRathi',
                              style: Heritage.heading(false, 30),
                            ),
                            Text(
                              t('ORGANIZER PORTAL', 'بوابة المنظم'),
                              style: Heritage.label,
                            ),
                          ],
                        ),
                      ),
                      IconButton(
                        tooltip: t('Refresh', 'تحديث'),
                        onPressed: _loading ? null : _load,
                        icon: const Icon(Icons.refresh, color: Heritage.gold),
                      ),
                      InkWell(
                        onTap: () async {
                          await context.push('/settings');
                          if (mounted) await _load();
                        },
                        borderRadius: BorderRadius.circular(30),
                        child: Container(
                          padding: const EdgeInsets.all(2),
                          decoration: BoxDecoration(
                            shape: BoxShape.circle,
                            border: Border.all(color: Heritage.gold),
                          ),
                          child: CircleAvatar(
                            radius: 21,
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
                        ? t('Welcome, organizer', 'أهلاً بك، أيها المنظم')
                        : t(tr('Welcome, {0}', [_name]), 'أهلاً، $_name'),
                    style: Heritage.heading(ar, 30),
                  ),
                  const SizedBox(height: 7),
                  Text(
                    t(
                      'Create · Manage · Grow experiences in Jordan',
                      'أنشئ وأدر وطوّر تجارب الأردن',
                    ),
                    style: Heritage.body,
                  ),
                  const SizedBox(height: 20),
                  HeritagePhotoCard(
                    photo: Heritage.petra,
                    title: t(
                      'Turn Jordan’s heritage into unforgettable experiences',
                      'حوّل تراث الأردن إلى تجارب لا تُنسى',
                    ),
                    subtitle: t(
                      'Host travelers and grow your impact.',
                      'استضف المسافرين ووسّع أثر تجاربك.',
                    ),
                    eyebrow: t('YOUR ORGANIZER HUB', 'مركز المنظم'),
                    cta: t('Create new event', 'إنشاء فعالية'),
                    height: 300,
                    arabic: ar,
                    onTap: () {
                      if (!_working) _edit();
                    },
                  ),
                  const SizedBox(height: 23),
                  Text(
                    t('Your performance', 'أداء أعمالك'),
                    style: Heritage.heading(ar, 24),
                  ),
                  const SizedBox(height: 11),
                  LayoutBuilder(
                    builder:
                        (context, c) => GridView(
                          gridDelegate:
                              SliverGridDelegateWithFixedCrossAxisCount(
                                crossAxisCount:
                                    c.maxWidth > 680
                                        ? 5
                                        : c.maxWidth >= 420
                                        ? 3
                                        : 2,
                                crossAxisSpacing: 8,
                                mainAxisSpacing: 8,
                                mainAxisExtent: 110,
                              ),
                          shrinkWrap: true,
                          physics: const NeverScrollableScrollPhysics(),
                          children: [
                            _metric(
                              t('Total events', 'الفعاليات'),
                              _events.length,
                              Icons.event,
                            ),
                            _metric(
                              t('Published', 'منشورة'),
                              live,
                              Icons.public,
                            ),
                            _metric(
                              t('Pending', 'معلقة'),
                              pending,
                              Icons.pending_actions,
                            ),
                            _metric(
                              t('Confirmed', 'مؤكدة'),
                              confirmed,
                              Icons.people_outline,
                            ),
                            _metric(
                              t('Market orders', 'طلبات السوق'),
                              _orders,
                              Icons.shopping_bag_outlined,
                            ),
                          ],
                        ),
                  ),
                  const SizedBox(height: 25),
                  Text(
                    t('Organizer tools', 'أدوات المنظم'),
                    style: Heritage.heading(ar, 26),
                  ),
                  const SizedBox(height: 7),
                  Text(
                    t(
                      'Everything you need to run your experiences.',
                      'كل ما تحتاجه لإدارة تجاربك.',
                    ),
                    style: Heritage.body,
                  ),
                  const SizedBox(height: 12),
                  LayoutBuilder(
                    builder:
                        (context, c) => GridView(
                          gridDelegate:
                              SliverGridDelegateWithFixedCrossAxisCount(
                                crossAxisCount:
                                    c.maxWidth > 680
                                        ? 4
                                        : c.maxWidth < 360
                                        ? 1
                                        : 2,
                                crossAxisSpacing: 10,
                                mainAxisSpacing: 10,
                                mainAxisExtent: 165,
                              ),
                          shrinkWrap: true,
                          physics: const NeverScrollableScrollPhysics(),
                          children: [
                            HeritagePhotoCard(
                              photo: Heritage.rum,
                              title: t('Trips & events', 'الرحلات والفعاليات'),
                              arabic: ar,
                              icon: Icons.event_outlined,
                              height: 165,
                              onTap: () => setState(() => _tab = 1),
                            ),
                            HeritagePhotoCard(
                              photo: Heritage.dana,
                              title: t('Booking requests', 'طلبات الحجز'),
                              arabic: ar,
                              icon: Icons.confirmation_number_outlined,
                              height: 165,
                              onTap: () => setState(() => _tab = 2),
                            ),
                            HeritagePhotoCard(
                              photo: Heritage.jerash,
                              title: t('Marketplace seller', 'بائع السوق'),
                              arabic: ar,
                              icon: Icons.shopping_bag_outlined,
                              height: 165,
                              onTap: () async {
                                await Navigator.of(context).push(
                                  MaterialPageRoute(
                                    builder:
                                        (_) => const MarketplaceWorkspace(
                                          manage: true,
                                        ),
                                  ),
                                );
                                if (mounted) await _load();
                              },
                            ),
                            HeritagePhotoCard(
                              photo: Heritage.petra,
                              title: t('Marketplace organizer', 'منظم السوق'),
                              arabic: ar,
                              icon: Icons.storefront_outlined,
                              height: 165,
                              onTap: () => setState(() => _tab = 4),
                            ),
                          ],
                        ),
                  ),
                  const SizedBox(height: 16),
                  HeritagePhotoCard(
                    photo: 'assets/images/places/amman-al-balad-markets.webp',
                    title: t(
                      'Taste Jordan · Food host',
                      'تذوّق الأردن · مضيف الطعام',
                    ),
                    subtitle: t(
                      'Create home-cooked meals and manage guest reservations.',
                      'أنشئ وجبات منزلية وأدر حجوزات الضيوف.',
                    ),
                    arabic: ar,
                    icon: Icons.restaurant_menu,
                    height: 175,
                    onTap:
                        () => Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const FoodHostWorkspace(),
                          ),
                        ),
                  ),
                  const SizedBox(height: 22),
                  HeritagePhotoCard(
                    photo: Heritage.dana,
                    title: t('Calendar & insights', 'التقويم والإحصاءات'),
                    arabic: ar,
                    icon: Icons.insights,
                    height: 150,
                    onTap:
                        () => Navigator.of(context).push(
                          MaterialPageRoute(
                            builder:
                                (_) => OrganizerInsights(
                                  events: _events,
                                  bookings: _bookings,
                                ),
                          ),
                        ),
                  ),
                  const SizedBox(height: 10),
                  HeritagePhotoCard(
                    photo: Heritage.jerash,
                    title: t(
                      'Attendance & ticket verification',
                      'الحضور والتحقق من التذاكر',
                    ),
                    arabic: ar,
                    icon: Icons.qr_code_scanner,
                    height: 150,
                    onTap:
                        () => Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const AttendanceEntry(),
                          ),
                        ),
                  ),
                  const SizedBox(height: 10),
                  FilledButton.icon(
                    style: Heritage.goldButton,
                    onPressed: _working ? null : () => _edit(null, 'market'),
                    icon: const Icon(Icons.campaign_outlined),
                    label: Text(
                      t('Create marketplace event', 'إنشاء فعالية سوق'),
                    ),
                  ),
                ],
                if (_tab == 1) ...[
                  Text(
                    t('My trips & events', 'رحلاتي وفعالياتي'),
                    style: Theme.of(context).textTheme.headlineSmall,
                  ),
                  if (_events.where((e) => e['kind'] != 'market').isEmpty)
                    Padding(
                      padding: const EdgeInsets.all(24),
                      child: Text(
                        t('Create your first event.', 'أنشئ فعاليتك الأولى.'),
                      ),
                    ),
                  for (final e in _events.where((e) => e['kind'] != 'market'))
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(14),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              e['title'].toString(),
                              style: Theme.of(context).textTheme.titleLarge,
                            ),
                            Text(
                              "${e['destination']} · ${e['kind']} · ${e['status']}",
                            ),
                            Text(
                              "${_date(e['starts_at'])} · ${e['price_jod']} JOD",
                            ),
                            Text(
                              "${_bookings.where((b) => b['event_id'] == e['id'] && b['status'] == 'confirmed').length}/${e['capacity']} ${t('confirmed', 'مؤكدة')}",
                            ),
                            if ((e['announcement']
                                    ?.toString()
                                    .trim()
                                    .isNotEmpty ??
                                false))
                              Text(e['announcement'].toString()),
                            Wrap(
                              spacing: 8,
                              children: [
                                if (e['status'] != 'cancelled')
                                  TextButton(
                                    onPressed: _working ? null : () => _edit(e),
                                    child: Text(
                                      t('Edit / announce', 'تعديل / إعلان'),
                                    ),
                                  ),
                                if (e['status'] == 'draft')
                                  TextButton(
                                    onPressed:
                                        _working
                                            ? null
                                            : () => _status(e, 'published'),
                                    child: Text(t('Publish', 'نشر')),
                                  ),
                                if (e['status'] != 'cancelled')
                                  TextButton(
                                    onPressed:
                                        _working
                                            ? null
                                            : () => _status(e, 'cancelled'),
                                    child: Text(t('Cancel', 'إلغاء')),
                                  ),
                              ],
                            ),
                          ],
                        ),
                      ),
                    ),
                  const SizedBox(height: 90),
                ],
                if (_tab == 2) ...[
                  Text(
                    t('Booking requests', 'طلبات الحجز'),
                    style: Theme.of(context).textTheme.headlineSmall,
                  ),
                  if (_bookings.isEmpty)
                    Padding(
                      padding: const EdgeInsets.all(24),
                      child: Text(t('No requests yet.', 'لا توجد طلبات بعد.')),
                    ),
                  for (final b in _bookings)
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(12),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              b['display_name'].toString(),
                              style: Theme.of(context).textTheme.titleMedium,
                            ),
                            Text("${_title(b['event_id'])} · ${b['status']}"),
                            TextButton.icon(
                              onPressed:
                                  () => Navigator.of(context).push(
                                    MaterialPageRoute(
                                      builder:
                                          (_) => BookingConversation(
                                            bookingId: b['id'].toString(),
                                          ),
                                    ),
                                  ),
                              icon: const Icon(Icons.forum_outlined),
                              label: Text(
                                t('Message traveler', 'مراسلة المسافر'),
                              ),
                            ),
                            if (b['status'] == 'pending')
                              Wrap(
                                spacing: 8,
                                children: [
                                  FilledButton(
                                    onPressed:
                                        _working
                                            ? null
                                            : () => _write(() async {
                                              await _db
                                                  .from('organizer_bookings')
                                                  .update({
                                                    'status': 'confirmed',
                                                  })
                                                  .eq('id', b['id'])
                                                  .select()
                                                  .single();
                                            }),
                                    child: Text(t('Confirm', 'تأكيد')),
                                  ),
                                  OutlinedButton(
                                    onPressed:
                                        _working
                                            ? null
                                            : () => _write(() async {
                                              await _db
                                                  .from('organizer_bookings')
                                                  .update({
                                                    'status': 'rejected',
                                                  })
                                                  .eq('id', b['id'])
                                                  .select()
                                                  .single();
                                            }),
                                    child: Text(t('Reject', 'رفض')),
                                  ),
                                ],
                              ),
                          ],
                        ),
                      ),
                    ),
                ],
                if (_tab == 4) ...[
                  Text(
                    t('Marketplace workspace', 'إدارة السوق'),
                    style: Theme.of(context).textTheme.headlineSmall,
                  ),
                  Card(
                    child: ListTile(
                      leading: const Icon(Icons.storefront),
                      title: Text(t('Marketplace seller', 'بائع السوق')),
                      subtitle: Text(
                        t(
                          'Products, stock and customer orders',
                          'المنتجات والمخزون وطلبات العملاء',
                        ),
                      ),
                      trailing: const Icon(Icons.chevron_right),
                      onTap:
                          () => Navigator.of(context).push(
                            MaterialPageRoute(
                              builder:
                                  (_) =>
                                      const MarketplaceWorkspace(manage: true),
                            ),
                          ),
                    ),
                  ),
                  const SizedBox(height: 12),
                  Text(
                    t('Marketplace organizer', 'منظم السوق'),
                    style: Theme.of(context).textTheme.titleLarge,
                  ),
                  OutlinedButton.icon(
                    onPressed:
                        () => Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => const VendorWorkspace(),
                          ),
                        ),
                    icon: const Icon(Icons.storefront_outlined),
                    label: Text(
                      t(
                        'Vendor applications & stalls',
                        'طلبات البائعين والأجنحة',
                      ),
                    ),
                  ),
                  FilledButton.icon(
                    onPressed: _working ? null : () => _edit(null, 'market'),
                    icon: const Icon(Icons.add),
                    label: Text(
                      t('Create marketplace event', 'إنشاء فعالية سوق'),
                    ),
                  ),
                  for (final e in _events.where((e) => e['kind'] == 'market'))
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(12),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              e['title'].toString(),
                              style: Theme.of(context).textTheme.titleLarge,
                            ),
                            Text(
                              "${e['destination']} · ${e['status']} · ${_date(e['starts_at'])}",
                            ),
                            Text(
                              "${_bookings.where((b) => b['event_id'] == e['id'] && b['status'] == 'confirmed').length}/${e['capacity']} ${t('confirmed', 'مؤكدة')}",
                            ),
                            Wrap(
                              spacing: 8,
                              children: [
                                if (e['status'] != 'cancelled')
                                  TextButton(
                                    onPressed: _working ? null : () => _edit(e),
                                    child: Text(
                                      t('Edit / announce', 'تعديل / إعلان'),
                                    ),
                                  ),
                                if (e['status'] == 'draft')
                                  TextButton(
                                    onPressed:
                                        _working
                                            ? null
                                            : () => _status(e, 'published'),
                                    child: Text(t('Publish', 'نشر')),
                                  ),
                                if (e['status'] != 'cancelled')
                                  TextButton(
                                    onPressed:
                                        _working
                                            ? null
                                            : () => _status(e, 'cancelled'),
                                    child: Text(t('Cancel', 'إلغاء')),
                                  ),
                                TextButton(
                                  onPressed: () => setState(() => _tab = 2),
                                  child: Text(t('Bookings', 'الحجوزات')),
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),
                    ),
                ],
                if (_tab == 3) ...[
                  ListTile(
                    leading: const Icon(Icons.person),
                    title: Text(t('Profile and settings', 'الملف والإعدادات')),
                    onTap: () => context.push('/settings'),
                  ),
                  ListTile(
                    leading: const Icon(Icons.logout),
                    title: Text(t('Sign out', 'تسجيل الخروج')),
                    onTap: () async {
                      await _db.auth.signOut();
                      if (context.mounted) context.go('/login');
                    },
                  ),
                ],
              ],
            ),
          );
  Widget _metric(String label, int? n, IconData icon) => Container(
    decoration: Heritage.panelDecoration(radius: 18),
    padding: const EdgeInsets.all(10),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Icon(icon, color: Heritage.gold, size: 20),
        const SizedBox(height: 5),
        Text(n == null ? '—' : '$n', style: Heritage.heading(ar, 25)),
        const SizedBox(height: 4),
        Text(
          label,
          maxLines: 2,
          overflow: TextOverflow.ellipsis,
          style: const TextStyle(color: Heritage.muted, fontSize: 12),
        ),
      ],
    ),
  );
}

class _EventEditor extends StatefulWidget {
  const _EventEditor({
    required this.event,
    required this.arabic,
    this.initialKind = 'trip',
  });
  final Map<String, dynamic>? event;
  final bool arabic;
  final String initialKind;
  @override
  State<_EventEditor> createState() => _EventEditorState();
}

class _EventEditorState extends State<_EventEditor> {
  final _form = GlobalKey<FormState>();
  late final TextEditingController _title,
      _destination,
      _description,
      _price,
      _capacity,
      _announcement,
      _whatsApp;
  late String _kind;
  late DateTime _date;
  String t(String en, String ar) => widget.arabic ? ar : tr(en);
  @override
  void initState() {
    super.initState();
    final e = widget.event;
    _title = TextEditingController(text: e?['title']?.toString() ?? '');
    _destination = TextEditingController(
      text: e?['destination']?.toString() ?? '',
    );
    _description = TextEditingController(
      text: e?['description']?.toString() ?? '',
    );
    _price = TextEditingController(text: e?['price_jod']?.toString() ?? '0');
    _capacity = TextEditingController(text: e?['capacity']?.toString() ?? '20');
    _announcement = TextEditingController(
      text: e?['announcement']?.toString() ?? '',
    );
    _whatsApp = TextEditingController(text: e?['whatsapp']?.toString() ?? '');
    _kind = e?['kind']?.toString() ?? widget.initialKind;
    _date =
        DateTime.tryParse(e?['starts_at']?.toString() ?? '')?.toLocal() ??
        DateTime.now().add(const Duration(days: 1));
  }

  @override
  void dispose() {
    for (final c in [
      _title,
      _destination,
      _description,
      _price,
      _capacity,
      _announcement,
      _whatsApp,
    ]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _pick() async {
    final now = DateTime.now();
    final first = DateTime(now.year, now.month, now.day);
    final last = first.add(const Duration(days: 3650));
    final selected = DateTime(_date.year, _date.month, _date.day);
    final initial =
        selected.isBefore(first)
            ? first
            : selected.isAfter(last)
            ? last
            : selected;
    final d = await showDatePicker(
      context: context,
      initialDate: initial,
      firstDate: first,
      lastDate: last,
    );
    if (d == null || !mounted) return;
    final time = await showTimePicker(
      context: context,
      initialTime: TimeOfDay.fromDateTime(_date),
    );
    if (time == null || !mounted) return;
    setState(
      () => _date = DateTime(d.year, d.month, d.day, time.hour, time.minute),
    );
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(
      widget.event == null
          ? t('New trip or event', 'رحلة أو فعالية جديدة')
          : t('Edit event', 'تعديل الفعالية'),
    ),
    content: Form(
      key: _form,
      child: SingleChildScrollView(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            _field(_title, t('Title', 'العنوان'), 120, 3),
            _field(_destination, t('Destination', 'الوجهة'), 120, 2),
            DropdownButtonFormField<String>(
              initialValue: _kind,
              items: [
                DropdownMenuItem(value: 'trip', child: Text(t('Trip', 'رحلة'))),
                DropdownMenuItem(
                  value: 'event',
                  child: Text(t('Event', 'فعالية')),
                ),
                DropdownMenuItem(
                  value: 'market',
                  child: Text(t('Marketplace event', 'فعالية سوق')),
                ),
              ],
              onChanged: (v) => setState(() => _kind = v ?? 'trip'),
            ),
            _field(_description, t('Description', 'الوصف'), 3000, 0),
            TextFormField(
              controller: _price,
              keyboardType: const TextInputType.numberWithOptions(
                decimal: true,
              ),
              decoration: InputDecoration(
                labelText: t('Price (JOD)', 'السعر (د.أ)'),
              ),
              validator: (v) {
                final n = double.tryParse(v ?? '');
                return n == null || !n.isFinite || n < 0 || n > 99999999
                    ? t('Invalid price', 'سعر غير صالح')
                    : null;
              },
            ),
            TextFormField(
              controller: _capacity,
              keyboardType: TextInputType.number,
              decoration: InputDecoration(labelText: t('Capacity', 'السعة')),
              validator: (v) {
                final n = int.tryParse(v ?? '');
                return n == null || n < 1 || n > 500
                    ? t('Use 1–500', 'استخدم ١–٥٠٠')
                    : null;
              },
            ),
            _field(_announcement, t('Announcement', 'الإعلان'), 1000, 0),
            TextFormField(
              controller: _whatsApp,
              keyboardType: TextInputType.phone,
              textDirection: TextDirection.ltr,
              decoration: InputDecoration(
                labelText: t(
                  'WhatsApp number (optional)',
                  'رقم واتساب (اختياري)',
                ),
                helperText: t(
                  'Everyone who sees the trip can see it',
                  'يراه كل من يشاهد الرحلة',
                ),
              ),
              validator:
                  (v) =>
                      (v ?? '').trim().isEmpty || normalizePhone(v!) != null
                          ? null
                          : t('Enter a valid number', 'أدخل رقمًا صحيحًا'),
            ),
            TextButton.icon(
              onPressed: _pick,
              icon: const Icon(Icons.calendar_month),
              label: Text(_date.toString().substring(0, 16)),
            ),
          ],
        ),
      ),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: Text(t('Back', 'رجوع')),
      ),
      FilledButton(
        onPressed: () {
          if (_form.currentState!.validate()) {
            Navigator.pop(context, {
              'title': _title.text.trim(),
              'destination': _destination.text.trim(),
              'description': _description.text.trim(),
              'kind': _kind,
              'starts_at': _date.toUtc().toIso8601String(),
              'price_jod': double.parse(_price.text),
              'capacity': int.parse(_capacity.text),
              'announcement': _announcement.text.trim(),
              // Left out when unused, so that this also works before the
              // column exists in the database.
              if (_whatsApp.text.trim().isNotEmpty ||
                  widget.event?['whatsapp'] != null)
                'whatsapp': normalizePhone(_whatsApp.text),
            });
          }
        },
        child: Text(t('Save', 'حفظ')),
      ),
    ],
  );
  Widget _field(TextEditingController c, String label, int max, int min) =>
      TextFormField(
        controller: c,
        maxLength: max,
        maxLines: max > 120 ? 3 : 1,
        decoration: InputDecoration(labelText: label),
        validator:
            (v) =>
                (v ?? '').trim().length < min ? t('Required', 'مطلوب') : null,
      );
}
