import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:go_router/go_router.dart';
import 'package:pretty_qr_code/pretty_qr_code.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/i18n/translate.dart';
import '../market/market_repository.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/widgets/app_back_leading.dart';

class BookingConversation extends StatefulWidget {
  const BookingConversation({super.key, required this.bookingId});
  final String bookingId;
  @override
  State<BookingConversation> createState() => _BookingConversationState();
}

class _BookingConversationState extends State<BookingConversation> {
  final db = Supabase.instance.client;
  final input = TextEditingController();
  List<Map<String, dynamic>> messages = [];
  bool loading = true, busy = false;
  String? error;
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : tr(en);
  @override
  void initState() {
    super.initState();
    load();
  }

  @override
  void dispose() {
    input.dispose();
    super.dispose();
  }

  Future<void> load() async {
    try {
      final rows = await db
          .from('portal_booking_messages')
          .select()
          .eq('booking_id', widget.bookingId)
          .order('created_at', ascending: false)
          .limit(100);
      if (mounted)
        setState(() {
          messages = rows;
          error = null;
        });
    } catch (_) {
      if (mounted)
        setState(
          () => error = t('Unable to load messages', 'تعذر تحميل الرسائل'),
        );
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  Future<void> send() async {
    final body = input.text.trim();
    if (busy || body.isEmpty || body.length > 2000) return;
    setState(() => busy = true);
    try {
      await db.from('portal_booking_messages').insert({
        'booking_id': widget.bookingId,
        'body': body,
      });
      if (mounted) {
        input.clear();
        await load();
      }
    } catch (_) {
      if (mounted)
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              t(
                'Message not sent. Booking must be active.',
                'لم ترسل الرسالة. يجب أن يكون الحجز نشطاً.',
              ),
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
    final uid = db.auth.currentUser?.id;
    return Scaffold(
      appBar: AppBar(
        title: Text(t('Reservation conversation', 'محادثة الحجز')),
        actions: [IconButton(onPressed: load, icon: const Icon(Icons.refresh))],
      ),
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child:
                  loading
                      ? const Center(child: CircularProgressIndicator())
                      : error != null
                      ? Center(
                        child: TextButton(onPressed: load, child: Text(error!)),
                      )
                      : messages.isEmpty
                      ? Center(
                        child: Text(
                          t(
                            'Start a private booking conversation.',
                            'ابدأ محادثة حجز خاصة.',
                          ),
                        ),
                      )
                      : ListView.builder(
                        reverse: true,
                        padding: const EdgeInsets.all(16),
                        itemCount: messages.length,
                        itemBuilder: (c, i) {
                          final m = messages[i];
                          final own = m['sender_id'] == uid;
                          return Align(
                            alignment:
                                own
                                    ? AlignmentDirectional.centerEnd
                                    : AlignmentDirectional.centerStart,
                            child: Container(
                              margin: const EdgeInsets.only(bottom: 10),
                              padding: const EdgeInsets.all(12),
                              constraints: const BoxConstraints(maxWidth: 300),
                              decoration:
                                  own
                                      ? Heritage.panelDecoration(radius: 16)
                                      : BoxDecoration(
                                        color:
                                            Theme.of(context)
                                                .colorScheme
                                                .surfaceContainerHighest,
                                        borderRadius: BorderRadius.circular(16),
                                      ),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    own
                                        ? t('You', 'أنت')
                                        : t('Booking partner', 'طرف الحجز'),
                                    style: TextStyle(
                                      fontSize: 12,
                                      color: own ? Heritage.gold : null,
                                    ),
                                  ),
                                  Text(
                                    m['body'].toString(),
                                    style:
                                        own
                                            ? const TextStyle(
                                              color: Heritage.cream,
                                            )
                                            : null,
                                  ),
                                ],
                              ),
                            ),
                          );
                        },
                      ),
            ),
            Padding(
              padding: const EdgeInsets.all(10),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: input,
                      maxLength: 2000,
                      minLines: 1,
                      maxLines: 3,
                      decoration: InputDecoration(
                        hintText: t('Message', 'رسالة'),
                        counterText: '',
                      ),
                    ),
                  ),
                  IconButton(
                    onPressed: busy ? null : send,
                    icon: const Icon(Icons.send_rounded),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class TravelWallet extends StatefulWidget {
  const TravelWallet({super.key, this.onOpenMenu, this.visits = 0});

  /// Changes each time the tab is opened, so kept-alive data is reloaded.
  final int visits;
  final VoidCallback? onOpenMenu;
  @override
  State<TravelWallet> createState() => _TravelWalletState();
}

class _TravelWalletState extends State<TravelWallet> {
  final db = Supabase.instance.client;
  List<Map<String, dynamic>> bookings = [],
      events = [],
      orders = [],
      attendance = [];
  bool loading = true;
  String? error;
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : tr(en);
  @override
  void initState() {
    super.initState();
    load();
  }

  @override
  void didUpdateWidget(TravelWallet old) {
    super.didUpdateWidget(old);
    if (old.visits != widget.visits) load();
  }

  Future<void> load() async {
    if (mounted) setState(() => loading = true);
    try {
      final uid = db.auth.currentUser!.id;
      final b = await db
          .from('organizer_bookings')
          .select()
          .eq('tourist_id', uid)
          .order('created_at', ascending: false);
      final ids = b.map((x) => x['event_id'] as String).toList();
      final e =
          ids.isEmpty
              ? <Map<String, dynamic>>[]
              : await db
                  .from('organizer_events')
                  .select('id,title,starts_at,status')
                  .inFilter('id', ids);
      final a =
          b.isEmpty
              ? <Map<String, dynamic>>[]
              : await db
                  .from('portal_attendance')
                  .select()
                  .inFilter(
                    'booking_id',
                    b.map((x) => x['id'] as String).toList(),
                  );
      final o = await db
          .from('marketplace_orders')
          .select()
          .eq('buyer_id', uid)
          .order('created_at', ascending: false);
      if (mounted)
        setState(() {
          bookings = b;
          events = e;
          orders = o;
          attendance = a;
          error = null;
        });
    } catch (_) {
      if (mounted)
        setState(() => error = t('Wallet unavailable', 'المحفظة غير متاحة'));
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

  Map<String, dynamic>? event(dynamic id) =>
      events.where((e) => e['id'] == id).firstOrNull;
  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    return Scaffold(
      appBar: AppBar(
        automaticallyImplyLeading: widget.onOpenMenu == null,
        leading:
            widget.onOpenMenu == null
                ? appBackLeading(context)
                : IconButton(
                  tooltip: t('Open menu', 'فتح القائمة'),
                  onPressed: widget.onOpenMenu,
                  icon: const Icon(Icons.menu_rounded),
                ),
        title: Text(t('Travel wallet & updates', 'محفظة السفر والتحديثات')),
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
                      photo: Heritage.cardo,
                      title: t(
                        'Your journey, in one place',
                        'رحلتك في مكان واحد',
                      ),
                      subtitle: t(
                        'Reservations, order status and attendance passes.',
                        'الحجوزات والطلبات وتصاريح الحضور.',
                      ),
                      height: 220,
                      arabic: ar,
                      icon: Icons.refresh_rounded,
                      onTap: load,
                    ),
                    const SizedBox(height: 18),
                    Text(
                      t('Reservations', 'الحجوزات'),
                      style: Theme.of(context).textTheme.headlineSmall,
                    ),
                    if (bookings.isEmpty)
                      _WalletEmpty(
                        text: t(
                          'No reservations yet. Trips you book will appear here.',
                          'لا توجد حجوزات بعد. ستظهر هنا الرحلات التي تحجزها.',
                        ),
                        action: t('Browse experiences', 'تصفّح التجارب'),
                        route: '/organized-trips',
                      ),
                    for (final b in bookings)
                      Card(
                        child: Padding(
                          padding: const EdgeInsets.all(14),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                event(b['event_id'])?['title']?.toString() ??
                                    t(
                                      'Event not currently published',
                                      'الفعالية غير منشورة حالياً',
                                    ),
                                style: Theme.of(context).textTheme.titleMedium,
                              ),
                              Text(
                                '${b['status']} · ${attendance.any((a) => a['booking_id'] == b['id']) ? t('Checked in', 'تم تسجيل الحضور') : t('Not checked in', 'لم يسجل الحضور')}',
                              ),
                              if (b['status'] == 'confirmed' &&
                                  event(b['event_id'])?['status'] ==
                                      'published')
                                TextButton.icon(
                                  onPressed:
                                      () => showDialog<void>(
                                        context: context,
                                        builder:
                                            (c) => AlertDialog(
                                              title: Text(
                                                t(
                                                  'Attendance pass',
                                                  'تصريح الحضور',
                                                ),
                                              ),
                                              content: Column(
                                                mainAxisSize: MainAxisSize.min,
                                                children: [
                                                  SizedBox(
                                                    width: 180,
                                                    height: 180,
                                                    child: ColoredBox(
                                                      color: Colors.white,
                                                      child: Padding(
                                                        padding:
                                                            const EdgeInsets.all(
                                                              12,
                                                            ),
                                                        child: PrettyQrView.data(
                                                          data:
                                                              b['id']
                                                                  .toString(),
                                                        ),
                                                      ),
                                                    ),
                                                  ),
                                                  const SizedBox(height: 10),
                                                  SelectableText(
                                                    b['id'].toString(),
                                                  ),
                                                  Text(
                                                    t(
                                                      'Show the organizer. This is not a payment receipt.',
                                                      'اعرضه للمنظم. هذا ليس إيصال دفع.',
                                                    ),
                                                  ),
                                                ],
                                              ),
                                              actions: [
                                                TextButton(
                                                  onPressed:
                                                      () => Clipboard.setData(
                                                        ClipboardData(
                                                          text:
                                                              b['id']
                                                                  .toString(),
                                                        ),
                                                      ),
                                                  child: Text(
                                                    t('Copy code', 'نسخ الرمز'),
                                                  ),
                                                ),
                                                TextButton(
                                                  onPressed:
                                                      () => Navigator.pop(c),
                                                  child: Text(
                                                    t('Close', 'إغلاق'),
                                                  ),
                                                ),
                                              ],
                                            ),
                                      ),
                                  icon: const Icon(Icons.qr_code_2),
                                  label: Text(
                                    t('Show attendance QR', 'عرض رمز الحضور'),
                                  ),
                                ),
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
                                  t('Message organizer', 'مراسلة المنظم'),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    const SizedBox(height: 18),
                    Text(
                      t('Marketplace orders', 'طلبات السوق'),
                      style: Theme.of(context).textTheme.headlineSmall,
                    ),
                    if (orders.isEmpty)
                      _WalletEmpty(
                        text: t(
                          'No orders yet. Marketplace orders will appear here.',
                          'لا توجد طلبات بعد. ستظهر هنا طلباتك من السوق.',
                        ),
                        action: t('Open marketplace', 'افتح السوق'),
                        route: '/marketplace',
                      ),
                    for (final o in orders)
                      Card(
                        child: ListTile(
                          title: Text(o['product_name'].toString()),
                          subtitle: Text(
                            '${o['quantity']} × ${o['unit_price_jod']} JOD',
                          ),
                          trailing: Text(orderStatusName(context, o['status'])),
                        ),
                      ),
                  ],
                ),
              ),
    );
  }
}

class AttendanceEntry extends StatefulWidget {
  const AttendanceEntry({super.key});

  static final _bookingCodePattern = RegExp(
    r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$',
  );

  static bool isValidBookingCode(String value) =>
      _bookingCodePattern.hasMatch(value.trim());

  @override
  State<AttendanceEntry> createState() => _AttendanceEntryState();
}

class _AttendanceEntryState extends State<AttendanceEntry> {
  SupabaseClient get db => Supabase.instance.client;
  final input = TextEditingController();
  final form = GlobalKey<FormState>();
  bool busy = false;

  String t(String en, String ar) =>
      mounted && context.read<AppProvider>().isArabic ? ar : tr(en);

  @override
  void dispose() {
    input.dispose();
    super.dispose();
  }

  void notice(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(
      context,
    ).showSnackBar(SnackBar(content: Text(message)));
  }

  Future<void> check() async {
    if (busy || !(form.currentState?.validate() ?? false)) return;
    final id = input.text.trim();
    setState(() => busy = true);
    try {
      final booking =
          await db
              .from('organizer_bookings')
              .select('id,display_name,status,event_id')
              .eq('id', id)
              .single();
      final event =
          await db
              .from('organizer_events')
              .select('title,organizer_id,status')
              .eq('id', booking['event_id'])
              .single();
      if (event['organizer_id'] != db.auth.currentUser?.id ||
          booking['status'] != 'confirmed' ||
          event['status'] != 'published') {
        throw StateError('Invalid pass');
      }
      if (!mounted) return;
      final ok = await showDialog<bool>(
        context: context,
        builder:
            (c) => AlertDialog(
              title: Text(t('Confirm attendance', 'تأكيد الحضور')),
              content: Text("${booking['display_name']} · ${event['title']}"),
              actions: [
                TextButton(
                  onPressed: () => Navigator.pop(c, false),
                  child: Text(t('Cancel', 'إلغاء')),
                ),
                FilledButton(
                  onPressed: () => Navigator.pop(c, true),
                  child: Text(t('Check in', 'تسجيل الحضور')),
                ),
              ],
            ),
      );
      if (ok != true || !mounted) return;
      await db.from('portal_attendance').insert({'booking_id': id});
      if (mounted) {
        input.clear();
        form.currentState?.reset();
        notice(t('Attendance recorded', 'تم تسجيل الحضور'));
      }
    } on StateError {
      notice(
        t(
          'Invalid pass or not your event.',
          'رمز غير صالح أو الفعالية ليست لك.',
        ),
      );
    } on PostgrestException catch (error) {
      if (error.code == '23505') {
        notice(
          t('Attendance was already recorded.', 'تم تسجيل الحضور مسبقاً.'),
        );
      } else if (error.code == 'PGRST116') {
        notice(
          t(
            'Pass not found or not available to this account.',
            'الرمز غير موجود أو غير متاح لهذا الحساب.',
          ),
        );
      } else {
        notice(
          t(
            'Unable to verify attendance. Please try again.',
            'تعذر التحقق من الحضور. حاول مجدداً.',
          ),
        );
      }
    } catch (_) {
      notice(
        t(
          'Unable to verify attendance. Check your connection and try again.',
          'تعذر التحقق من الحضور. تحقق من الاتصال وحاول مجدداً.',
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
      appBar: AppBar(title: Text(t('Attendance check-in', 'تسجيل الحضور'))),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 520),
          child: Form(
            key: form,
            child: ListView(
              padding: const EdgeInsets.all(20),
              children: [
                const Icon(Icons.qr_code_2, size: 76),
                const SizedBox(height: 20),
                Text(
                  t(
                    'Enter the booking code from the tourist wallet. Camera scanning is not enabled yet.',
                    'أدخل رمز الحجز من محفظة السائح. المسح بالكاميرا غير متاح بعد.',
                  ),
                ),
                const SizedBox(height: 15),
                TextFormField(
                  controller: input,
                  enabled: !busy,
                  textInputAction: TextInputAction.done,
                  onFieldSubmitted: (_) => check(),
                  decoration: InputDecoration(
                    labelText: t('Booking code', 'رمز الحجز'),
                  ),
                  validator:
                      (value) =>
                          AttendanceEntry.isValidBookingCode(value ?? '')
                              ? null
                              : t(
                                'Enter a valid booking code.',
                                'أدخل رمز حجز صالحاً.',
                              ),
                ),
                const SizedBox(height: 12),
                FilledButton(
                  onPressed: busy ? null : check,
                  child:
                      busy
                          ? const SizedBox(
                            width: 20,
                            height: 20,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          )
                          : Text(t('Verify and check in', 'تحقق وسجل الحضور')),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _WalletEmpty extends StatelessWidget {
  const _WalletEmpty({
    required this.text,
    required this.action,
    required this.route,
  });
  final String text, action, route;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 8, bottom: 14),
    child: Card(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 14, 16, 8),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(text),
            TextButton(
              onPressed: () => context.push(route),
              child: Text(action),
            ),
          ],
        ),
      ),
    ),
  );
}
