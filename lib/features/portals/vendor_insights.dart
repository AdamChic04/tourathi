import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';

class VendorWorkspace extends StatefulWidget {
  const VendorWorkspace({super.key});
  @override
  State<VendorWorkspace> createState() => _VendorWorkspaceState();
}

class _VendorWorkspaceState extends State<VendorWorkspace> {
  final db = Supabase.instance.client;
  List<Map<String, dynamic>> events = [], requests = [];
  bool loading = true, busy = false;
  String? error;
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : tr(en);
  @override
  void initState() {
    super.initState();
    load();
  }

  Future<void> load() async {
    if (mounted) setState(() => loading = true);
    try {
      final uid = db.auth.currentUser!.id;
      final a = await db
          .from('organizer_events')
          .select()
          .eq('kind', 'market')
          .eq('organizer_id', uid);
      final p = await db
          .from('organizer_events')
          .select()
          .eq('kind', 'market')
          .eq('status', 'published');
      final r = await db
          .from('portal_vendor_requests')
          .select()
          .order('created_at', ascending: false);
      if (mounted)
        setState(() {
          events =
              {
                for (final e in [...a, ...p]) e['id']: e,
              }.values.toList();
          requests = r;
          error = null;
        });
    } catch (_) {
      if (mounted)
        setState(
          () =>
              error = t(
                'Vendor workspace unavailable',
                'مساحة البائعين غير متاحة',
              ),
        );
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  Future<void> write(Future<void> Function() f) async {
    if (busy) return;
    setState(() => busy = true);
    try {
      await f();
      await load();
    } catch (e) {
      if (mounted)
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              e is PostgrestException
                  ? e.message
                  : t('Update failed', 'تعذر التحديث'),
            ),
          ),
        );
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  Future<String?> ask(String title, String label, int max) async {
    String value = '';
    return showDialog<String>(
      context: context,
      builder:
          (c) => AlertDialog(
            title: Text(title),
            content: TextField(
              maxLength: max,
              onChanged: (s) => value = s,
              decoration: InputDecoration(labelText: label),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(c),
                child: Text(t('Cancel', 'إلغاء')),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(c, value.trim()),
                child: Text(t('Continue', 'متابعة')),
              ),
            ],
          ),
    );
  }

  Future<void> apply(Map<String, dynamic> event) async {
    final name = await ask(
      t('Vendor application', 'طلب مشاركة'),
      t('Business name', 'اسم النشاط'),
      120,
    );
    if (name == null || name.length < 2 || !mounted) return;
    final desc = await ask(
      t('Describe your products', 'صف منتجاتك'),
      t('Description', 'الوصف'),
      1000,
    );
    if (desc == null || !mounted) return;
    await write(() async {
      await db.from('portal_vendor_requests').insert({
        'event_id': event['id'],
        'business_name': name,
        'description': desc,
      });
    });
  }

  Future<void> approve(Map<String, dynamic> request) async {
    final stall = await ask(
      t('Approve and assign stall', 'الموافقة وتخصيص جناح'),
      t('Stall number or name', 'رقم أو اسم الجناح'),
      80,
    );
    if (stall == null || stall.isEmpty || !mounted) return;
    await write(() async {
      await db
          .from('portal_vendor_requests')
          .update({'status': 'approved', 'stall': stall})
          .eq('id', request['id'])
          .select()
          .single();
    });
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final uid = db.auth.currentUser?.id;
    return Scaffold(
      appBar: AppBar(
        title: Text(t('Vendor & stall management', 'إدارة البائعين والأجنحة')),
        actions: [IconButton(onPressed: load, icon: const Icon(Icons.refresh))],
      ),
      body:
          loading
              ? const Center(child: CircularProgressIndicator())
              : error != null
              ? Center(child: TextButton(onPressed: load, child: Text(error!)))
              : RefreshIndicator(
                onRefresh: load,
                child: ListView(
                  physics: const AlwaysScrollableScrollPhysics(),
                  padding: const EdgeInsets.all(16),
                  children: [
                    HeritagePhotoCard(
                      photo: Heritage.jerash,
                      title: t(
                        'Bring local makers together',
                        'اجمع الحرفيين المحليين',
                      ),
                      height: 210,
                      arabic: ar,
                      onTap: load,
                    ),
                    const SizedBox(height: 14),
                    if (busy) const LinearProgressIndicator(),
                    Text(
                      t('Your marketplace events', 'فعاليات سوقك'),
                      style: Theme.of(context).textTheme.headlineSmall,
                    ),
                    for (final e in events.where(
                      (e) => e['organizer_id'] == uid,
                    )) ...[
                      Card(
                        child: ListTile(
                          title: Text(e['title'].toString()),
                          subtitle: Text(e['status'].toString()),
                        ),
                      ),
                      for (final r in requests.where(
                        (r) => r['event_id'] == e['id'],
                      ))
                        Card(
                          child: Padding(
                            padding: const EdgeInsets.all(12),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  r['business_name'].toString(),
                                  style:
                                      Theme.of(context).textTheme.titleMedium,
                                ),
                                Text(r['description'].toString()),
                                Text('${r['status']} · ${r['stall'] ?? '—'}'),
                                Wrap(
                                  children: [
                                    TextButton(
                                      onPressed: busy ? null : () => approve(r),
                                      child: Text(
                                        t(
                                          'Approve / assign stall',
                                          'موافقة / تخصيص جناح',
                                        ),
                                      ),
                                    ),
                                    TextButton(
                                      onPressed:
                                          busy
                                              ? null
                                              : () => write(() async {
                                                await db
                                                    .from(
                                                      'portal_vendor_requests',
                                                    )
                                                    .update({
                                                      'status': 'rejected',
                                                      'stall': null,
                                                    })
                                                    .eq('id', r['id'])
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
                    const SizedBox(height: 20),
                    Text(
                      t('Apply as a vendor', 'التقديم كبائع'),
                      style: Theme.of(context).textTheme.headlineSmall,
                    ),
                    for (final e in events.where(
                      (e) =>
                          e['organizer_id'] != uid &&
                          e['status'] == 'published' &&
                          (DateTime.tryParse(
                                e['starts_at'].toString(),
                              )?.isAfter(DateTime.now()) ??
                              false),
                    ))
                      Card(
                        child: ListTile(
                          title: Text(e['title'].toString()),
                          subtitle: Text(e['destination'].toString()),
                          trailing: TextButton(
                            onPressed:
                                busy ||
                                        requests.any(
                                          (r) =>
                                              r['event_id'] == e['id'] &&
                                              r['vendor_id'] == uid,
                                        )
                                    ? null
                                    : () => apply(e),
                            child: Text(t('Apply', 'تقديم')),
                          ),
                        ),
                      ),
                    const SizedBox(height: 16),
                    Text(
                      t('My vendor applications', 'طلباتي كبائع'),
                      style: Theme.of(context).textTheme.headlineSmall,
                    ),
                    for (final r in requests.where(
                      (r) => r['vendor_id'] == uid,
                    ))
                      Card(
                        child: ListTile(
                          title: Text(r['business_name'].toString()),
                          subtitle: Text(
                            '${r['status']} · ${r['stall'] ?? '—'}',
                          ),
                        ),
                      ),
                  ],
                ),
              ),
    );
  }
}

class OrganizerInsights extends StatefulWidget {
  const OrganizerInsights({
    super.key,
    required this.events,
    required this.bookings,
  });
  final List<Map<String, dynamic>> events, bookings;
  @override
  State<OrganizerInsights> createState() => _OrganizerInsightsState();
}

class _OrganizerInsightsState extends State<OrganizerInsights> {
  DateTime month = DateTime(DateTime.now().year, DateTime.now().month);
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : tr(en);
  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final list =
        widget.events.where((e) {
          final d = DateTime.tryParse(e['starts_at'].toString())?.toLocal();
          return d != null && d.year == month.year && d.month == month.month;
        }).toList();
    final ids = list.map((e) => e['id']).toSet();
    final b =
        widget.bookings.where((b) => ids.contains(b['event_id'])).toList();
    final confirmed = b.where((b) => b['status'] == 'confirmed').length;
    final capacity = list.fold<int>(
      0,
      (s, e) => s + (e['capacity'] as num).toInt(),
    );
    final estimate = list.fold<double>(
      0,
      (s, e) =>
          s +
          (e['price_jod'] as num).toDouble() *
              b
                  .where(
                    (x) =>
                        x['event_id'] == e['id'] &&
                        x['status'] == 'confirmed' &&
                        e['status'] == 'published',
                  )
                  .length,
    );
    return Scaffold(
      appBar: AppBar(
        title: Text(t('Calendar & insights', 'التقويم والإحصاءات')),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          HeritagePhotoCard(
            photo: Heritage.rum,
            title: t('Plan ahead', 'خطط للمستقبل'),
            subtitle: t(
              'Monthly schedule and reservation performance',
              'الجدول الشهري وأداء الحجوزات',
            ),
            height: 200,
            arabic: ar,
            onTap:
                () => setState(
                  () =>
                      month = DateTime(
                        DateTime.now().year,
                        DateTime.now().month,
                      ),
                ),
          ),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              IconButton(
                onPressed:
                    () => setState(
                      () => month = DateTime(month.year, month.month - 1),
                    ),
                icon: const Icon(Icons.chevron_left),
              ),
              Text(
                '${month.year} / ${month.month}',
                style: Theme.of(context).textTheme.titleLarge,
              ),
              IconButton(
                onPressed:
                    () => setState(
                      () => month = DateTime(month.year, month.month + 1),
                    ),
                icon: const Icon(Icons.chevron_right),
              ),
            ],
          ),
          for (final m in [
            (t('Scheduled events', 'الفعاليات المجدولة'), '${list.length}'),
            (t('Confirmed reservations', 'الحجوزات المؤكدة'), '$confirmed'),
            (
              t('Capacity utilization', 'نسبة الإشغال'),
              capacity == 0
                  ? '—'
                  : '${(100 * confirmed / capacity).toStringAsFixed(1)}%',
            ),
            (
              t(
                'Estimated confirmed booking value (not revenue)',
                'قيمة الحجوزات المؤكدة التقديرية (ليست إيراداً)',
              ),
              '${estimate.toStringAsFixed(2)} JOD',
            ),
          ])
            Card(child: ListTile(title: Text(m.$1), trailing: Text(m.$2))),
          Text(
            t('Monthly agenda', 'جدول الشهر'),
            style: Theme.of(context).textTheme.headlineSmall,
          ),
          for (final e in list)
            Card(
              child: ListTile(
                leading: const Icon(Icons.event),
                title: Text(e['title'].toString()),
                subtitle: Text(
                  '${DateTime.parse(e['starts_at'].toString()).toLocal().toString().substring(0, 16)} · ${e['status']}',
                ),
                trailing: Text(
                  '${b.where((x) => x['event_id'] == e['id'] && x['status'] == 'confirmed').length}/${e['capacity']}',
                ),
              ),
            ),
          if (list.isEmpty)
            Text(
              t('No scheduled events this month', 'لا توجد فعاليات هذا الشهر'),
            ),
        ],
      ),
    );
  }
}
