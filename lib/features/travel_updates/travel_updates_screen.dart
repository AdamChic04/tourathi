import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/theme/app_typography.dart';

/// Account activity from the same records used by the travel wallet.
class TravelUpdatesScreen extends StatefulWidget {
  const TravelUpdatesScreen({super.key});
  @override
  State<TravelUpdatesScreen> createState() => _TravelUpdatesState();
}

class _TravelUpdatesState extends State<TravelUpdatesScreen> {
  List<({String title, String status, IconData icon, DateTime date})> _items =
      [];
  bool _loading = true;
  bool _failed = false;
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : tr(en);

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (mounted)
      setState(() {
        _loading = true;
        _failed = false;
      });
    try {
      final db = Supabase.instance.client;
      final uid = db.auth.currentUser?.id;
      if (uid == null) throw StateError('Sign in required');
      final bookings = await db
          .from('organizer_bookings')
          .select('status,created_at,organizer_events(title)')
          .eq('tourist_id', uid)
          .order('created_at', ascending: false)
          .limit(50);
      final orders = await db
          .from('marketplace_orders')
          .select('product_name,status,created_at')
          .eq('buyer_id', uid)
          .order('created_at', ascending: false)
          .limit(50);
      final items =
          <({String title, String status, IconData icon, DateTime date})>[
            for (final b in bookings)
              (
                title:
                    (b['organizer_events'] as Map?)?['title']?.toString() ??
                    t('Booking', 'الحجز'),
                status: b['status'].toString(),
                icon: Icons.event_available_outlined,
                date:
                    DateTime.tryParse(b['created_at'].toString()) ??
                    DateTime.fromMillisecondsSinceEpoch(0),
              ),
            for (final o in orders)
              (
                title: o['product_name'].toString(),
                status: o['status'].toString(),
                icon: Icons.shopping_bag_outlined,
                date:
                    DateTime.tryParse(o['created_at'].toString()) ??
                    DateTime.fromMillisecondsSinceEpoch(0),
              ),
          ]..sort((a, b) => b.date.compareTo(a.date));
      if (mounted) setState(() => _items = items);
    } catch (_) {
      if (mounted)
        setState(() {
          _failed = true;
          _items = [];
        });
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  String _status(String status) {
    final labels = {
      'pending': t('Pending', 'قيد الانتظار'),
      'confirmed': t('Confirmed', 'مؤكد'),
      'accepted': t('Accepted', 'مقبول'),
      'rejected': t('Rejected', 'مرفوض'),
      'cancelled': t('Cancelled', 'ملغى'),
      'fulfilled': t('Fulfilled', 'تم التسليم'),
    };
    return labels[status] ?? status;
  }

  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    final colors = Theme.of(context).colorScheme;
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(t('Travel updates', 'تحديثات السفر')),
        actions: [
          IconButton(
            onPressed: _loading ? null : _load,
            tooltip: t('Refresh', 'تحديث'),
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 700),
          child: RefreshIndicator(
            onRefresh: _load,
            child: ListView(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.all(20),
              children: [
                Container(
                  padding: const EdgeInsets.all(24),
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(26),
                    gradient: const LinearGradient(
                      colors: [Color(0xFF143C30), Color(0xFF35664C)],
                      begin: Alignment.topLeft,
                      end: Alignment.bottomRight,
                    ),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Icon(
                        Icons.notifications_active_outlined,
                        color: Color(0xFFF1C676),
                        size: 32,
                      ),
                      const SizedBox(height: 12),
                      Text(
                        t('Your travel activity', 'نشاط رحلاتك'),
                        style: const TextStyle(
                          color: Colors.white,
                          fontFamily: AppTypography.displayFont,
                          fontFamilyFallback: AppTypography.displayFallback,
                          fontSize: 26,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                      const SizedBox(height: 6),
                      Text(
                        t(
                          'Track booking and marketplace order status in one place.',
                          'تابع حالة حجوزاتك وطلبات السوق في مكان واحد.',
                        ),
                        style: const TextStyle(color: Colors.white70),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 20),
                if (_loading)
                  const LinearProgressIndicator()
                else if (_failed)
                  TextButton.icon(
                    onPressed: _load,
                    icon: const Icon(Icons.refresh),
                    label: Text(
                      t(
                        'Unable to load updates. Retry',
                        'تعذر تحميل التحديثات. أعد المحاولة',
                      ),
                    ),
                  ),
                if (!_loading && !_failed && _items.isEmpty)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 32),
                    child: Column(
                      children: [
                        Text(
                          t(
                            'When you book a trip or order from the marketplace, its status will appear here.',
                            'عندما تحجز رحلة أو تطلب من السوق، ستظهر حالتها هنا.',
                          ),
                          textAlign: TextAlign.center,
                        ),
                        const SizedBox(height: 12),
                        OutlinedButton(
                          onPressed: () => context.push('/organized-trips'),
                          child: Text(t('Browse experiences', 'تصفّح التجارب')),
                        ),
                      ],
                    ),
                  ),
                for (final item in _items)
                  Card(
                    child: ListTile(
                      leading: CircleAvatar(
                        backgroundColor: colors.primaryContainer,
                        child: Icon(
                          item.icon,
                          color: colors.onPrimaryContainer,
                        ),
                      ),
                      title: Text(
                        item.title,
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
                      subtitle: Text(
                        '${_status(item.status)} · ${MaterialLocalizations.of(context).formatMediumDate(item.date.toLocal())}',
                      ),
                      trailing: const Icon(Icons.chevron_right),
                      onTap:
                          () => context.push(
                            item.icon == Icons.event_available_outlined
                                ? '/travel-wallet'
                                : '/marketplace',
                          ),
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
