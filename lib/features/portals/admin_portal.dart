import '../../core/i18n/translate.dart';
import '../../core/widgets/workspace_frame.dart';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';
import '../../data/models/models.dart';
import '../food/taste_jordan_screen.dart';
import '../market/seller_research.dart';

typedef AdminRow = Map<String, dynamic>;
String _s(AdminRow row, String key) => row[key]?.toString() ?? '';
String _date(dynamic value) {
  final d = DateTime.tryParse(value?.toString() ?? '');
  return d == null ? '—' : DateFormat('d MMM y · HH:mm').format(d.toLocal());
}

class AdminPortal extends StatefulWidget {
  const AdminPortal({super.key});
  @override
  State<AdminPortal> createState() => _AdminPortalState();
}

class _AdminPortalState extends State<AdminPortal> {
  SupabaseClient get db => Supabase.instance.client;
  final search = TextEditingController();
  AdminRow metrics = {};
  List<AdminRow> accounts = [],
      places = [],
      reports = [],
      events = [],
      products = [],
      restrictions = [],
      audit = [],
      roles = [];
  int tab = 0, mode = 0;
  String filter = 'all';
  bool loading = true, busy = false;
  String? error;
  Set<String> unavailable = {};
  DateTime? refreshed;
  bool get ar => context.read<AppProvider>().isArabic;
  String t(String en, String arabic) => ar ? arabic : tr(en);
  /// Shops and home cooks that wait for an answer.
  Future<int> _newSellers() async {
    var waiting = 0;
    for (final table in ['shops', 'home_cooks']) {
      try {
        final rows = await db
            .from(table)
            .select('user_id')
            .eq('status', 'pending');
        waiting += rows.length;
      } catch (_) {
        // The other numbers are still worth showing.
      }
    }
    return waiting;
  }

  int n(String key) => (metrics[key] as num?)?.toInt() ?? 0;
  List<(IconData, String)> get tabs => [
    (Icons.dashboard_outlined, t('Overview', 'نظرة عامة')),
    (Icons.manage_accounts_outlined, t('Accounts', 'الحسابات')),
    (Icons.landscape_outlined, t('Destinations', 'الوجهات')),
    (Icons.storefront_outlined, t('Operations', 'العمليات')),
    (Icons.flag_outlined, t('Reports', 'البلاغات')),
    (Icons.history, t('Audit log', 'سجل التدقيق')),
  ];
  @override
  void initState() {
    super.initState();
    load();
  }

  @override
  void dispose() {
    search.dispose();
    super.dispose();
  }

  Future<void> load() async {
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
      if (role['role'] != 'admin') throw StateError('Administrator required');
      final failed = <String>{};
      // Keep independent sections available when an unrelated query fails.
      Future<dynamic> fetch(
        String key,
        Future<dynamic> Function() query,
      ) async {
        try {
          final value = await query();
          if (value == null) throw StateError('Missing response');
          return value;
        } catch (_) {
          failed.add(key);
          return null;
        }
      }

      final result = await Future.wait<dynamic>([
        fetch('metrics', () async {
          final summary = await db.rpc('admin_dashboard_summary') as Map;
          return {...summary, 'new_sellers': await _newSellers()};
        }),
        fetch('accounts', () async => await db.rpc('admin_account_directory')),
        fetch(
          'places',
          () async => await db
              .from('places')
              .select(
                'id,name_en,name_ar,governorate,category,is_published,description_en,description_ar,image_asset',
              )
              .order('name_en'),
        ),
        fetch(
          'reports',
          () async => await db
              .from('content_reports')
              .select()
              .order('created_at', ascending: false)
              .limit(500),
        ),
        fetch(
          'events',
          () async => await db
              .from('organizer_events')
              .select()
              .order('created_at', ascending: false)
              .limit(500),
        ),
        fetch(
          'products',
          () async => await db
              .from('marketplace_products')
              .select()
              .order('created_at', ascending: false)
              .limit(500),
        ),
        fetch(
          'restrictions',
          () async =>
              await db.from('admin_listing_restrictions').select().limit(1000),
        ),
        fetch(
          'audit',
          () async => await db
              .from('admin_control_audit')
              .select()
              .order('created_at', ascending: false)
              .limit(200),
        ),
        fetch(
          'roles',
          () async => await db
              .from('portal_role_audit')
              .select()
              .order('created_at', ascending: false)
              .limit(200),
        ),
      ]);
      List<AdminRow> rows(int i) =>
          result[i] == null
              ? <AdminRow>[]
              : List<AdminRow>.from(result[i] as List);
      if (mounted) {
        setState(() {
          metrics =
              result[0] == null
                  ? <String, dynamic>{}
                  : Map<String, dynamic>.from(result[0] as Map);
          accounts = rows(1);
          places = rows(2);
          reports = rows(3);
          events = rows(4);
          products = rows(5);
          restrictions = rows(6);
          audit = rows(7);
          roles = rows(8);
          unavailable = failed;
          refreshed = DateTime.now();
        });
      }
    } catch (_) {
      if (mounted)
        setState(
          () =>
              error = t(
                'Unable to load the control center. Verify access and connectivity.',
                'تعذر تحميل لوحة الإدارة. تحقق من الصلاحيات والاتصال.',
              ),
        );
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  Future<void> write(Future<void> Function() action) async {
    if (busy) return;
    setState(() => busy = true);
    try {
      await action();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(t('Changes saved', 'تم حفظ التغييرات'))),
        );
        await load();
      }
    } catch (e) {
      if (mounted)
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              e is PostgrestException
                  ? e.message
                  : t('Could not save changes', 'تعذر الحفظ'),
            ),
          ),
        );
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  void open(int index) {
    setState(() {
      tab = index;
      filter = 'all';
      search.clear();
    });
  }

  String name(dynamic id) {
    final r = accounts.where((a) => a['user_id'] == id).firstOrNull;
    return r == null
        ? (id?.toString() ?? '—')
        : _s(r, 'full_name').trim().isNotEmpty
        ? _s(r, 'full_name')
        : _s(r, 'email');
  }

  bool match(String v) =>
      v.toLowerCase().contains(search.text.trim().toLowerCase());
  String label(String s) => switch (s) {
    'tourist' => t('Traveler', 'مسافر'),
    'organizer' => t('Organizer', 'منظم'),
    'seller' => t('Seller', 'بائع'),
    'admin' => t('Administrator', 'مدير'),
    'published' => t('Published', 'منشور'),
    'unpublished' => t('Unpublished', 'غير منشور'),
    'restricted' => t('Restricted', 'مقيد'),
    'draft' => t('Draft', 'مسودة'),
    'cancelled' => t('Cancelled', 'ملغى'),
    'open' => t('Open', 'مفتوح'),
    'reviewing' => t('In review', 'قيد المراجعة'),
    'resolved' => t('Resolved', 'تم الحل'),
    'dismissed' => t('Dismissed', 'مغلق'),
    'approved' => t('Approved', 'مقبول'),
    'rejected' => t('Rejected', 'مرفوض'),
    'archived' => t('Archived', 'مؤرشف'),
    'released' => t('Released', 'تم رفع القيد'),
    _ => s,
  };
  Color tint(String s) => switch (s) {
    'published' ||
    'approved' ||
    'resolved' ||
    'released' => const Color(0xFF83DAB4),
    'restricted' || 'rejected' || 'cancelled' => const Color(0xFFF5A38B),
    _ => Heritage.gold,
  };
  Future<bool> confirm(String title, String detail) async =>
      (await showDialog<bool>(
        context: context,
        builder:
            (c) => AlertDialog(
              title: Text(title),
              content: Text(detail),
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
      )) ==
      true;
  Future<void> role(AdminRow r, String value) async {
    if (r['role'] == 'admin' || r['role'] == value) return;
    if (await confirm(
          t('Change account permissions?', 'تغيير الصلاحيات؟'),
          '${name(r['user_id'])}: ${label(_s(r, 'role'))} → ${label(value)}',
        ) &&
        mounted) {
      await write(() async {
        await db
            .from('account_roles')
            .update({'role': value})
            .eq('user_id', r['user_id'])
            .select()
            .single();
      });
    }
  }

  Future<void> publish(AdminRow p) async {
    final value = p['is_published'] != true;
    if (await confirm(
          value
              ? t('Publish destination?', 'نشر الوجهة؟')
              : t('Hide destination?', 'إخفاء الوجهة؟'),
          t(
            'The online catalog updates on refresh. Offline copies may be older.',
            'يتم تحديث الدليل عند الاتصال. قد تكون النسخ دون اتصال قديمة.',
          ),
        ) &&
        mounted) {
      await write(() async {
        await db
            .from('places')
            .update({'is_published': value})
            .eq('id', p['id'])
            .select()
            .single();
      });
    }
  }

  Future<void> editPlace(AdminRow p) async {
    final changes = await showDialog<AdminRow>(
      context: context,
      builder: (_) => _PlaceEditor(row: p, ar: ar),
    );
    if (changes != null && mounted)
      await write(() async {
        await db
            .from('places')
            .update(changes)
            .eq('id', p['id'])
            .select()
            .single();
      });
  }

  AdminRow? restricted(String kind, dynamic id) =>
      restrictions
          .where(
            (r) =>
                r['entity_type'] == kind &&
                r['entity_id'] == id &&
                r['active'] == true,
          )
          .firstOrNull;
  Future<void> moderate(String kind, AdminRow r) async {
    final block = restricted(kind, r['id']) == null;
    final reason = await showDialog<String>(
      context: context,
      builder:
          (_) => _ReasonEditor(title: _s(r, 'title'), block: block, ar: ar),
    );
    if (reason != null && mounted)
      await write(() async {
        await db.rpc(
          'admin_moderate_listing',
          params: {
            'p_type': kind,
            'p_id': r['id'],
            'p_restrict': block,
            'p_reason': reason,
          },
        );
      });
  }

  Future<void> food() async {
    await Navigator.of(
      context,
    ).push(MaterialPageRoute(builder: (_) => const FoodReviewWorkspace()));
    if (mounted) await load();
  }

  Future<void> signOut() async {
    await db.auth.signOut();
    if (mounted) context.go('/login?portal=admin');
  }

  Widget gap([double h = 12]) => SizedBox(height: h);
  Widget panel(Widget child, {double padding = 15}) => Container(
    padding: EdgeInsets.all(padding),
    decoration: BoxDecoration(
      color: Heritage.panel,
      borderRadius: BorderRadius.circular(16),
      border: Border.all(color: Heritage.gold.withValues(alpha: .19)),
      boxShadow: const [
        BoxShadow(
          color: Color(0x20000000),
          blurRadius: 10,
          offset: Offset(0, 3),
        ),
      ],
    ),
    child: child,
  );
  Widget heading(String title, String detail) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      Text(title, style: Heritage.heading(ar, 28)),
      gap(7),
      Text(detail, style: Heritage.body),
    ],
  );
  Widget badge(String state) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 5),
    decoration: BoxDecoration(
      border: Border.all(color: tint(state).withValues(alpha: .55)),
      borderRadius: BorderRadius.circular(12),
      color: tint(state).withValues(alpha: .12),
    ),
    child: Text(
      label(state),
      style: TextStyle(
        fontWeight: FontWeight.bold,
        color: tint(state),
        fontSize: 12,
      ),
    ),
  );
  Widget metric(String title, String key, IconData icon, VoidCallback? tap) =>
      Material(
        color: Colors.transparent,
        child: InkWell(
          onTap: tap,
          borderRadius: BorderRadius.circular(18),
          child: panel(
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(icon, color: Heritage.gold, size: 22),
                gap(8),
                Text('${n(key)}', style: Heritage.heading(ar, 29)),
                gap(3),
                Text(
                  title,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: Heritage.body,
                ),
              ],
            ),
            padding: 12,
          ),
        ),
      );
  Widget grid(List<Widget> children) => LayoutBuilder(
    builder:
        (_, c) => GridView.builder(
          gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount:
                c.maxWidth >= 740
                    ? 4
                    : c.maxWidth >= 480
                    ? 3
                    : 2,
            mainAxisExtent: 142,
            mainAxisSpacing: 10,
            crossAxisSpacing: 10,
          ),
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          itemCount: children.length,
          itemBuilder: (_, index) => children[index],
        ),
  );
  Widget linkTile(
    IconData icon,
    String title,
    String subtitle,
    VoidCallback tap,
  ) => Padding(
    padding: const EdgeInsets.only(bottom: 9),
    child: panel(
      ListTile(
        contentPadding: EdgeInsets.zero,
        leading: Icon(icon, color: Heritage.gold, size: 29),
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.w800)),
        subtitle: Text(subtitle, style: Heritage.body),
        trailing: const Icon(Icons.chevron_right, color: Heritage.gold),
        onTap: tap,
      ),
      padding: 10,
    ),
  );
  Widget empty(String title) => panel(
    Row(
      children: [
        const Icon(Icons.inbox_outlined, color: Heritage.gold),
        const SizedBox(width: 10),
        Expanded(child: Text(title, style: Heritage.body)),
      ],
    ),
  );
  Widget filters(String hint, List<String> options) => Column(
    children: [
      TextField(
        controller: search,
        onChanged: (_) => setState(() {}),
        decoration: InputDecoration(
          prefixIcon: const Icon(Icons.search, color: Heritage.gold),
          hintText: hint,
          filled: true,
          fillColor: Heritage.panel,
          border: OutlineInputBorder(borderRadius: BorderRadius.circular(14)),
        ),
      ),
      gap(5),
      SizedBox(
        height: 44,
        child: ListView(
          scrollDirection: Axis.horizontal,
          children: [
            for (final s in options)
              Padding(
                padding: const EdgeInsetsDirectional.only(end: 7),
                child: ChoiceChip(
                  selected: filter == s,
                  onSelected: (_) => setState(() => filter = s),
                  label: Text(s == 'all' ? t('All', 'الكل') : label(s)),
                ),
              ),
          ],
        ),
      ),
    ],
  );
  Widget card(
    String title,
    String subtitle, {
    String? state,
    String? image,
    List<Widget> details = const [],
    Widget? actions,
  }) => Padding(
    padding: const EdgeInsets.only(bottom: 10),
    child: panel(
      Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              if (image != null && image.isNotEmpty) ...[
                ClipRRect(
                  borderRadius: BorderRadius.circular(10),
                  child: Image.asset(
                    Place.normalizeLocalImageAsset(image),
                    width: 58,
                    height: 58,
                    fit: BoxFit.cover,
                    errorBuilder:
                        (_, __, ___) => const SizedBox(
                          width: 58,
                          height: 58,
                          child: Icon(
                            Icons.landscape_outlined,
                            color: Heritage.gold,
                          ),
                        ),
                  ),
                ),
                const SizedBox(width: 12),
              ],
              Expanded(
                child: Text(
                  title,
                  style: const TextStyle(
                    color: Heritage.cream,
                    fontWeight: FontWeight.bold,
                    fontSize: 17,
                  ),
                ),
              ),
            ],
          ),
          if (state != null) ...[gap(7), badge(state)],
          gap(5),
          Text(subtitle, style: Heritage.body),
          ...details,
          if (actions != null) ...[gap(7), actions],
        ],
      ),
    ),
  );
  List<Widget> overview() => [
    Container(
      padding: const EdgeInsets.all(22),
      decoration: BoxDecoration(
        color: Heritage.forest,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Heritage.gold.withValues(alpha: .3)),
      ),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  t('ADMIN WORKSPACE', 'مساحة الإدارة'),
                  style: Heritage.label,
                ),
                gap(8),
                Text(
                  t('Platform overview', 'نظرة على المنصة'),
                  style: Heritage.heading(ar, 30),
                ),
                gap(6),
                Text(
                  t(
                    'Monitor activity and manage TouRathi’s destinations, accounts and reviews.',
                    'تابع النشاط وأدر وجهات تراثي وحساباته ومراجعاته.',
                  ),
                  style: Heritage.body,
                ),
              ],
            ),
          ),
          if (MediaQuery.sizeOf(context).width >= 700) ...[
            const SizedBox(width: 18),
            const Icon(
              Icons.account_balance_outlined,
              color: Heritage.gold,
              size: 48,
            ),
          ],
        ],
      ),
    ),
    gap(24),
    heading(
      t('Platform activity', 'نشاط المنصة'),
      t(
        'Live totals from the Tourathi database.',
        'إجماليات مباشرة من قاعدة البيانات.',
      ),
    ),
    gap(),
    grid([
      metric(
        t('Registered accounts', 'الحسابات المسجلة'),
        'accounts',
        Icons.people_outline,
        () => open(1),
      ),
      metric(
        t('Organizers', 'المنظمون'),
        'organizers',
        Icons.workspace_premium_outlined,
        () => open(1),
      ),
      metric(
        t('Published destinations', 'الوجهات المنشورة'),
        'destinations',
        Icons.place_outlined,
        () => open(2),
      ),
      metric(
        t('Open reports', 'البلاغات المفتوحة'),
        'open_reports',
        Icons.flag_outlined,
        () => open(4),
      ),
      metric(
        t('Upcoming events', 'الفعاليات القادمة'),
        'published_events',
        Icons.event_outlined,
        () {
          open(3);
          setState(() => mode = 0);
        },
      ),
      metric(
        t('Published products', 'المنتجات المنشورة'),
        'published_products',
        Icons.shopping_bag_outlined,
        () {
          open(3);
          setState(() => mode = 1);
        },
      ),
      metric(
        t('New sellers and cooks to check', 'بائعون وطهاة جدد للمراجعة'),
        'new_sellers',
        Icons.add_business_outlined,
        food,
      ),
      metric(
        t('Food approvals pending', 'وجبات تنتظر الموافقة'),
        'pending_food',
        Icons.restaurant_menu,
        food,
      ),
      metric(
        t('Upcoming local meals', 'وجبات محلية قادمة'),
        'published_food',
        Icons.ramen_dining,
        food,
      ),
    ]),
    gap(22),
    heading(
      t('Operations', 'العمليات'),
      t(
        'Reservation and order counts, not actual payments.',
        'عدد الحجوزات والطلبات وليس المدفوعات.',
      ),
    ),
    gap(),
    grid([
      metric(
        t('Trip reservations', 'حجوزات الرحلات'),
        'trip_bookings',
        Icons.route_outlined,
        null,
      ),
      metric(
        t('Meal reservations', 'حجوزات الوجبات'),
        'meal_bookings',
        Icons.dinner_dining,
        null,
      ),
      metric(
        t('Marketplace orders', 'طلبات السوق'),
        'market_orders',
        Icons.shopping_cart_outlined,
        null,
      ),
      metric(
        t('Pending vendor requests', 'طلبات البائعين المعلقة'),
        'vendor_requests',
        Icons.local_mall_outlined,
        null,
      ),
    ]),
    gap(22),
    heading(
      t('Review queues', 'قوائم المراجعة'),
      t(
        'Resolve issues and manage platform safety.',
        'عالج المشكلات وأدر سلامة المنصة.',
      ),
    ),
    gap(),
    linkTile(
      Icons.restaurant_menu,
      t('Sellers and food hosts', 'البائعون ومضيفو الطعام'),
      t(
        tr('{0} pending submissions', [
          n('pending_food') + n('new_sellers'),
        ]),
        '${n('pending_food') + n('new_sellers')} طلبات معلقة',
      ),
      food,
    ),
    linkTile(
      Icons.manage_search,
      t('Seller research', 'بائعون محتملون'),
      t('Shops and home kitchens to invite', 'متاجر ومطابخ منزلية لدعوتها'),
      () => Navigator.of(context).push(
        MaterialPageRoute<void>(builder: (_) => const SellerResearchScreen()),
      ),
    ),
    linkTile(
      Icons.gavel,
      t('Event and marketplace moderation', 'مراجعة الفعاليات والسوق'),
      t(
        tr('{0} active restrictions', [n('restrictions')]),
        '${n('restrictions')} قيود نشطة',
      ),
      () => open(3),
    ),
    linkTile(
      Icons.flag_outlined,
      t('Content reports', 'بلاغات المحتوى'),
      t(
        tr('{0} unresolved reports', [n('open_reports')]),
        '${n('open_reports')} بلاغات مفتوحة',
      ),
      () => open(4),
    ),
    linkTile(
      Icons.history,
      t('Audit trail', 'سجل التدقيق'),
      t('Review administrator activity', 'راجع النشاط الإداري'),
      () => open(5),
    ),
  ];
  List<Widget> accountPage() {
    final rows =
        accounts
            .where(
              (r) =>
                  (filter == 'all' || r['role'] == filter) &&
                  match('${r['full_name']} ${r['email']} ${r['user_id']}'),
            )
            .toList();
    return [
      heading(
        t('Account directory', 'دليل الحسابات'),
        t(
          'Search accounts and manage non-administrator roles.',
          'ابحث عن الحسابات وأدر الصلاحيات.',
        ),
      ),
      gap(),
      filters(
        t('Search name, email or ID', 'ابحث بالاسم أو البريد أو المعرف'),
        ['all', 'tourist', 'organizer', 'seller', 'admin'],
      ),
      gap(),
      if (rows.isEmpty)
        empty(t('No matching accounts', 'لا توجد حسابات مطابقة')),
      for (final r in rows)
        card(
          name(r['user_id']),
          '${_s(r, 'email')} · ${_date(r['created_at'])}',
          state: _s(r, 'role'),
          details: [
            gap(5),
            Text(
              r['verified'] == true
                  ? t('Email verified', 'البريد مؤكد')
                  : t('Email not verified', 'البريد غير مؤكد'),
              style: TextStyle(
                color:
                    r['verified'] == true
                        ? const Color(0xFF83DAB4)
                        : Heritage.gold,
              ),
            ),
            SelectableText(
              _s(r, 'user_id'),
              style: Heritage.body.copyWith(fontSize: 12),
            ),
          ],
          actions:
              r['role'] == 'admin'
                  ? Text(
                    t('Protected administrator role', 'صلاحية مدير محمية'),
                    style: Heritage.body,
                  )
                  : Wrap(
                    spacing: 7,
                    runSpacing: 5,
                    children: [
                      for (final v in ['tourist', 'organizer', 'seller'])
                        OutlinedButton(
                          onPressed:
                              busy || r['role'] == v ? null : () => role(r, v),
                          child: Text(label(v)),
                        ),
                    ],
                  ),
        ),
    ];
  }

  List<Widget> placePage() {
    final rows =
        places
            .where(
              (p) =>
                  (filter == 'all' ||
                      (p['is_published'] == true) == (filter == 'published')) &&
                  match(
                    '${p['name_en']} ${p['name_ar']} ${p['governorate']} ${p['category']}',
                  ),
            )
            .toList();
    return [
      heading(
        t('Destination catalog', 'دليل الوجهات'),
        t(
          'Edit bilingual content and manage publication.',
          'عدّل المحتوى باللغتين وأدر النشر.',
        ),
      ),
      gap(),
      filters(
        t('Search destination or governorate', 'ابحث عن وجهة أو محافظة'),
        ['all', 'published', 'unpublished'],
      ),
      gap(),
      if (rows.isEmpty)
        empty(t('No matching destinations', 'لا توجد وجهات مطابقة')),
      for (final p in rows)
        card(
          _s(p, ar ? 'name_ar' : 'name_en'),
          '${p['governorate']} · ${p['category']}',
          image: _s(p, 'image_asset'),
          state: p['is_published'] == true ? 'published' : 'unpublished',
          details: [
            gap(5),
            Text(
              _s(p, ar ? 'description_ar' : 'description_en'),
              maxLines: 3,
              overflow: TextOverflow.ellipsis,
              style: Heritage.body,
            ),
          ],
          actions: Wrap(
            spacing: 8,
            children: [
              TextButton.icon(
                onPressed: busy ? null : () => editPlace(p),
                icon: const Icon(Icons.edit_outlined),
                label: Text(t('Edit', 'تعديل')),
              ),
              OutlinedButton.icon(
                onPressed: busy ? null : () => publish(p),
                icon: Icon(
                  p['is_published'] == true
                      ? Icons.visibility_off_outlined
                      : Icons.visibility_outlined,
                ),
                label: Text(
                  p['is_published'] == true
                      ? t('Hide', 'إخفاء')
                      : t('Publish', 'نشر'),
                ),
              ),
            ],
          ),
        ),
    ];
  }

  List<Widget> operations() {
    final kind = mode == 0 ? 'event' : 'product';
    final rows =
        (mode == 0 ? events : products).where((r) {
          final blocked = restricted(kind, r['id']) != null,
              live =
                  mode == 0
                      ? r['status'] == 'published'
                      : r['published'] == true;
          return (filter == 'all' ||
                  (filter == 'restricted' && blocked) ||
                  (filter == 'published' && live && !blocked)) &&
              match(
                '${r['title']} ${r['destination']} ${r['category']} ${name(r['organizer_id'])}',
              );
        }).toList();
    return [
      heading(
        t('Operations & moderation', 'العمليات والإشراف'),
        t(
          'Restrict listings to prevent republication until released.',
          'قيّد العروض لمنع إعادة نشرها حتى رفع القيد.',
        ),
      ),
      gap(),
      linkTile(
        Icons.restaurant_menu,
        t('Taste Jordan approvals', 'مراجعة تذوّق الأردن'),
        t(
          tr('{0} meals awaiting approval', [n('pending_food')]),
          '${n('pending_food')} وجبات تنتظر الموافقة',
        ),
        food,
      ),
      Wrap(
        spacing: 8,
        children: [
          ChoiceChip(
            label: Text(t('Trips & events', 'الرحلات والفعاليات')),
            selected: mode == 0,
            onSelected:
                (_) => setState(() {
                  mode = 0;
                  filter = 'all';
                }),
          ),
          ChoiceChip(
            label: Text(t('Marketplace products', 'منتجات السوق')),
            selected: mode == 1,
            onSelected:
                (_) => setState(() {
                  mode = 1;
                  filter = 'all';
                }),
          ),
        ],
      ),
      gap(),
      filters(t('Search listing or organizer', 'ابحث عن عرض أو منظم'), [
        'all',
        'published',
        'restricted',
      ]),
      gap(),
      if (rows.isEmpty) empty(t('No matching listings', 'لا توجد عروض مطابقة')),
      for (final r in rows)
        card(
          _s(r, 'title'),
          mode == 0
              ? '${r['destination']} · ${_date(r['starts_at'])} · ${r['price_jod']} JOD'
              : '${r['category']} · ${r['price_jod']} JOD · ${r['stock']} ${t('in stock', 'المخزون')}',
          state:
              restricted(kind, r['id']) != null
                  ? 'restricted'
                  : mode == 0
                  ? _s(r, 'status')
                  : r['published'] == true
                  ? 'published'
                  : 'unpublished',
          details: [
            gap(5),
            Text(
              '${t('Organizer', 'المنظم')}: ${name(r['organizer_id'])}',
              style: Heritage.body,
            ),
            Text(
              _s(r, 'description'),
              style: Heritage.body,
              maxLines: 4,
              overflow: TextOverflow.ellipsis,
            ),
            if (restricted(kind, r['id']) != null)
              Text(
                '${t('Reason', 'السبب')}: ${restricted(kind, r['id'])!['reason']}',
                style: const TextStyle(color: Heritage.gold),
              ),
          ],
          actions: OutlinedButton.icon(
            onPressed: busy ? null : () => moderate(kind, r),
            icon: Icon(
              restricted(kind, r['id']) == null
                  ? Icons.visibility_off_outlined
                  : Icons.lock_open,
            ),
            label: Text(
              restricted(kind, r['id']) == null
                  ? t('Restrict listing', 'تقييد العرض')
                  : t('Lift restriction', 'رفع القيد'),
            ),
          ),
        ),
    ];
  }

  /// Content that an administrator may take down, and where it is stored.
  static const _removable = {
    'journal_entry': 'travel_journal_entries',
    'journal_comment': 'travel_journal_comments',
    'community_story': 'portal_stories',
    'group_message': 'portal_group_messages',
    'product_review': 'product_reviews',
  };

  Future<void> _removeReported(AdminRow r, String table) async {
    final sure = await showDialog<bool>(
      context: context,
      builder:
          (d) => AlertDialog(
            title: Text(t('Remove this content?', 'إزالة هذا المحتوى؟')),
            content: Text(
              t(
                'It is deleted for everyone and cannot be brought back.',
                'سيُحذف لدى الجميع ولا يمكن استرجاعه.',
              ),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(d, false),
                child: Text(t('Cancel', 'إلغاء')),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(d, true),
                child: Text(t('Remove', 'إزالة')),
              ),
            ],
          ),
    );
    if (sure != true || !mounted) return;
    await write(() async {
      await db.from(table).delete().eq('id', r['content_id']);
      await db
          .from('content_reports')
          .update({'status': 'resolved'})
          .eq('id', r['id'])
          .select()
          .single();
    });
  }

  List<Widget> reportPage() {
    final rows =
        reports
            .where(
              (r) =>
                  (filter == 'all' || r['status'] == filter) &&
                  match(
                    '${r['content_type']} ${r['reason']} ${r['details']} ${r['content_id']}',
                  ),
            )
            .toList();
    return [
      heading(
        t('Report center', 'مركز البلاغات'),
        t(
          'Review and document reported content.',
          'راجع ووثّق بلاغات المحتوى.',
        ),
      ),
      gap(),
      filters(
        t(
          'Search type, reason or content ID',
          'ابحث بالنوع أو السبب أو المعرف',
        ),
        ['all', 'open', 'reviewing', 'resolved', 'dismissed'],
      ),
      gap(),
      if (rows.isEmpty)
        empty(t('No matching reports', 'لا توجد بلاغات مطابقة')),
      for (final r in rows)
        card(
          '${_s(r, 'content_type').replaceAll('_', ' ')} · ${r['reason']}',
          '${_date(r['created_at'])} · ${name(r['reporter_id'])}',
          state: _s(r, 'status'),
          details: [
            gap(6),
            SelectableText(_s(r, 'details'), style: Heritage.body),
            SelectableText(
              '${t('Content ID', 'معرف المحتوى')}: ${r['content_id']}',
              style: Heritage.body,
            ),
          ],
          actions: Wrap(
            spacing: 6,
            children: [
              for (final s in ['reviewing', 'resolved', 'dismissed'])
                TextButton(
                  onPressed:
                      busy || r['status'] == s
                          ? null
                          : () => write(() async {
                            await db
                                .from('content_reports')
                                .update({'status': s})
                                .eq('id', r['id'])
                                .select()
                                .single();
                          }),
                  child: Text(label(s)),
                ),
              if (_removable[r['content_type']] case final table?)
                OutlinedButton(
                  onPressed: busy ? null : () => _removeReported(r, table),
                  child: Text(t('Remove content', 'إزالة المحتوى')),
                ),
              if (r['content_type'] == 'food_meal' ||
                  r['content_type'] == 'home_cook')
                OutlinedButton(
                  onPressed: food,
                  child: Text(t('Review meals', 'مراجعة الوجبات')),
                ),
            ],
          ),
        ),
    ];
  }

  List<Widget> auditPage() {
    final all = <AdminRow>[
      for (final a in audit)
        {
          ...a,
          'title': '${a['entity_type']} · ${label(_s(a, 'action'))}',
          'desc': _s(a, 'detail'),
        },
      for (final a in roles)
        {
          ...a,
          'title': t('Account role change', 'تغيير صلاحية الحساب'),
          'desc':
              '${name(a['target_id'])}: ${label(_s(a, 'old_role'))} → ${label(_s(a, 'new_role'))}',
          'entity_id': a['target_id'],
        },
    ]..sort((a, b) => _s(b, 'created_at').compareTo(_s(a, 'created_at')));
    final rows =
        all
            .where((r) => match('${r['title']} ${r['desc']} ${r['entity_id']}'))
            .toList();
    return [
      heading(
        t('Audit trail', 'سجل التدقيق'),
        t(
          'Recent account and moderation activity.',
          'آخر نشاطات الحسابات والإشراف.',
        ),
      ),
      gap(),
      TextField(
        controller: search,
        onChanged: (_) => setState(() {}),
        decoration: InputDecoration(
          prefixIcon: const Icon(Icons.search),
          hintText: t('Search activity', 'ابحث في النشاط'),
          border: const OutlineInputBorder(),
        ),
      ),
      gap(),
      if (rows.isEmpty) empty(t('No recorded activity', 'لا يوجد نشاط مسجل')),
      for (final r in rows)
        card(
          _s(r, 'title'),
          '${name(r['actor_id'])} · ${_date(r['created_at'])}',
          details: [
            Text(_s(r, 'desc'), style: Heritage.body),
            SelectableText('${r['entity_id']}', style: Heritage.body),
          ],
        ),
    ];
  }

  List<Widget> page() => switch (tab) {
    0 => overview(),
    1 => accountPage(),
    2 => placePage(),
    3 => operations(),
    4 => reportPage(),
    _ => auditPage(),
  };
  Widget navigationItem(int index, {VoidCallback? close}) {
    final selected = tab == index;
    final item = tabs[index];
    return Padding(
      padding: const EdgeInsets.only(bottom: 4),
      child: Semantics(
        selected: selected,
        button: true,
        child: Material(
          color:
              selected
                  ? Heritage.gold.withValues(alpha: .15)
                  : Colors.transparent,
          borderRadius: BorderRadius.circular(12),
          child: InkWell(
            borderRadius: BorderRadius.circular(12),
            onTap: () {
              close?.call();
              open(index);
            },
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 13),
              child: Row(
                children: [
                  Icon(
                    item.$1,
                    size: 22,
                    color: selected ? Heritage.gold : Heritage.muted,
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      item.$2,
                      style: TextStyle(
                        color: selected ? Heritage.gold : Heritage.cream,
                        fontWeight:
                            selected ? FontWeight.w700 : FontWeight.w500,
                        fontSize: 14,
                      ),
                    ),
                  ),
                  if (selected)
                    Container(
                      width: 3,
                      height: 19,
                      decoration: BoxDecoration(
                        color: Heritage.gold,
                        borderRadius: BorderRadius.circular(3),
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

  Widget sidebar({VoidCallback? close}) => Container(
    width: 244,
    color: Heritage.forest,
    padding: const EdgeInsets.fromLTRB(16, 22, 16, 14),
    child: SafeArea(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(
                  color: Heritage.gold.withValues(alpha: .12),
                  borderRadius: BorderRadius.circular(13),
                ),
                child: const Icon(
                  Icons.account_balance_outlined,
                  color: Heritage.gold,
                  size: 25,
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('TouRathi', style: Heritage.heading(false, 23)),
                    Text(
                      t('Admin workspace', 'مساحة الإدارة'),
                      style: Heritage.body.copyWith(fontSize: 12),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 26),
          Expanded(
            child: ListView(
              padding: EdgeInsets.zero,
              children: [
                navigationItem(0, close: close),
                const SizedBox(height: 18),
                Padding(
                  padding: const EdgeInsetsDirectional.only(
                    start: 12,
                    bottom: 9,
                  ),
                  child: Text(
                    t('MANAGEMENT', 'الإدارة'),
                    style: Heritage.label,
                  ),
                ),
                for (final index in [1, 2, 3])
                  navigationItem(index, close: close),
                const SizedBox(height: 18),
                Padding(
                  padding: const EdgeInsetsDirectional.only(
                    start: 12,
                    bottom: 9,
                  ),
                  child: Text(
                    t('GOVERNANCE', 'الرقابة'),
                    style: Heritage.label,
                  ),
                ),
                for (final index in [4, 5]) navigationItem(index, close: close),
              ],
            ),
          ),
          Divider(color: Heritage.gold.withValues(alpha: .2)),
          TextButton.icon(
            onPressed: () {
              close?.call();
              context.push('/settings');
            },
            icon: const Icon(Icons.settings_outlined),
            label: Text(t('Settings', 'الإعدادات')),
          ),
          TextButton.icon(
            onPressed: signOut,
            icon: const Icon(Icons.logout),
            label: Text(t('Sign out', 'تسجيل الخروج')),
          ),
        ],
      ),
    ),
  );
  bool get sectionUnavailable {
    final required = switch (tab) {
      0 => {'metrics'},
      1 => {'accounts'},
      2 => {'places'},
      3 => {'events', 'products', 'restrictions'},
      4 => {'reports'},
      _ => {'audit', 'roles'},
    };
    return required.any(unavailable.contains);
  }

  Widget body() => Column(
    children: [
      if (busy) const LinearProgressIndicator(),
      if (loading)
        const Expanded(
          child: Center(child: CircularProgressIndicator(color: Heritage.gold)),
        )
      else if (error != null || sectionUnavailable)
        Expanded(
          child: Center(
            child: Padding(
              padding: const EdgeInsets.all(20),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    error ??
                        t(
                          'This section could not be loaded. Please retry.',
                          'تعذر تحميل هذا القسم. يرجى المحاولة مجدداً.',
                        ),
                    textAlign: TextAlign.center,
                  ),
                  gap(),
                  FilledButton(
                    onPressed: load,
                    child: Text(t('Retry', 'إعادة المحاولة')),
                  ),
                ],
              ),
            ),
          ),
        )
      else
        Expanded(
          child: RefreshIndicator(
            onRefresh: load,
            child: Center(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 1080),
                child: ListView(
                  key: ValueKey('admin-section-$tab'),
                  physics: const AlwaysScrollableScrollPhysics(),
                  padding: const EdgeInsets.fromLTRB(18, 12, 18, 28),
                  children: [
                    if (refreshed != null)
                      Align(
                        alignment: AlignmentDirectional.centerEnd,
                        child: Text(
                          '${t('Updated', 'آخر تحديث')} ${DateFormat.Hm().format(refreshed!)}',
                          style: Heritage.body.copyWith(fontSize: 12),
                        ),
                      ),
                    gap(8),
                    ...page(),
                  ],
                ),
              ),
            ),
          ),
        ),
    ],
  );
  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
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
        outlinedButtonTheme: OutlinedButtonThemeData(
          style: OutlinedButton.styleFrom(
            foregroundColor: Heritage.gold,
            side: BorderSide(color: Heritage.gold.withValues(alpha: .45)),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(12),
            ),
          ),
        ),
      ),
      child: WorkspaceFrame(
        title: tabs[tab].$2,
        administration: t('TouRathi administration', 'إدارة تراثي'),
        refreshLabel: t('Refresh', 'تحديث'),
        loading: loading,
        onRefresh: load,
        sidebar: (close) => sidebar(close: close),
        content: KeyedSubtree(key: ValueKey(tab), child: body()),
        section: tab,
      ),
    );
  }
}

class _PlaceEditor extends StatefulWidget {
  const _PlaceEditor({required this.row, required this.ar});
  final AdminRow row;
  final bool ar;
  @override
  State<_PlaceEditor> createState() => _PlaceEditorState();
}

class _PlaceEditorState extends State<_PlaceEditor> {
  final form = GlobalKey<FormState>();
  late final fields = <String, TextEditingController>{
    for (final k in ['name_en', 'name_ar', 'description_en', 'description_ar'])
      k: TextEditingController(text: _s(widget.row, k)),
  };
  @override
  void dispose() {
    for (final c in fields.values) {
      c.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(widget.ar ? 'تعديل الوجهة' : tr('Edit destination')),
    content: SizedBox(
      width: 480,
      child: SingleChildScrollView(
        child: Form(
          key: form,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              for (final f in fields.entries)
                TextFormField(
                  controller: f.value,
                  maxLength: f.key.startsWith('description') ? 4000 : 120,
                  maxLines: f.key.startsWith('description') ? 4 : 1,
                  decoration: InputDecoration(
                    labelText: switch (f.key) {
                      'name_en' => 'English name',
                      'name_ar' => 'الاسم العربي',
                      'description_en' => 'English description',
                      _ => 'الوصف العربي',
                    },
                  ),
                  validator:
                      (v) =>
                          (v ?? '').trim().isEmpty
                              ? (widget.ar ? 'مطلوب' : tr('Required'))
                              : null,
                ),
            ],
          ),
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
              for (final f in fields.entries) f.key: f.value.text.trim(),
            });
        },
        child: Text(widget.ar ? 'حفظ' : tr('Save')),
      ),
    ],
  );
}

class _ReasonEditor extends StatefulWidget {
  const _ReasonEditor({
    required this.title,
    required this.block,
    required this.ar,
  });
  final String title;
  final bool block, ar;
  @override
  State<_ReasonEditor> createState() => _ReasonEditorState();
}

class _ReasonEditorState extends State<_ReasonEditor> {
  final form = GlobalKey<FormState>();
  final reason = TextEditingController();
  String t(String en, String ar) => widget.ar ? ar : tr(en);
  @override
  void dispose() {
    reason.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(
      widget.block
          ? t('Restrict listing', 'تقييد العرض')
          : t('Lift restriction', 'رفع القيد'),
    ),
    content: SingleChildScrollView(
      child: Form(
        key: form,
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(widget.title, style: Theme.of(context).textTheme.titleLarge),
            const SizedBox(height: 10),
            Text(
              widget.block
                  ? t(
                    'Hides this listing and blocks republication. Existing bookings and orders are retained.',
                    'يخفي العرض ويمنع إعادة النشر مع الاحتفاظ بالحجوزات والطلبات.',
                  )
                  : t(
                    'The organizer can publish it again. It stays hidden until they do.',
                    'يمكن للمنظم إعادة نشره. يبقى مخفياً حتى ينشره.',
                  ),
            ),
            TextFormField(
              controller: reason,
              maxLines: 3,
              maxLength: 500,
              decoration: InputDecoration(labelText: t('Reason', 'السبب')),
              validator:
                  (v) =>
                      (v ?? '').trim().length < 3
                          ? t('Enter a reason', 'أدخل السبب')
                          : null,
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
          if (form.currentState!.validate())
            Navigator.pop(context, reason.text.trim());
        },
        child: Text(t('Confirm', 'تأكيد')),
      ),
    ],
  );
}
