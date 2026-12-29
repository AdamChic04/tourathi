import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/theme/app_typography.dart';
import '../../core/widgets/heritage_design.dart';
import '../../core/widgets/example_preview.dart';
import '../../core/auth/sign_in_gate.dart';
import '../food/restaurants_tab.dart';

class OrganizerDiscoveryScreen extends StatefulWidget {
  const OrganizerDiscoveryScreen({super.key, this.onOpenMenu});
  final VoidCallback? onOpenMenu;

  @override
  State<OrganizerDiscoveryScreen> createState() => _DiscoveryState();
}

class _DiscoveryState extends State<OrganizerDiscoveryScreen> {
  List<Map<String, dynamic>> _events = [], _requests = [];
  bool _loading = true, _busy = false, _requestsOnly = false;
  String? _error;
  SupabaseClient get _db => Supabase.instance.client;
  String t(String en, String ar) =>
      context.read<AppProvider>().isArabic ? ar : tr(en);

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _cancel(Map<String, dynamic> request) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder:
          (dialog) => AlertDialog(
            title: Text(t('Cancel this request?', 'إلغاء هذا الطلب؟')),
            content: Text(
              t(
                'You will not be able to request this experience again.',
                'لن تتمكن من طلب هذه التجربة مرة أخرى.',
              ),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.pop(dialog, false),
                child: Text(t('Keep request', 'الاحتفاظ بالطلب')),
              ),
              FilledButton(
                onPressed: () => Navigator.pop(dialog, true),
                child: Text(t('Cancel request', 'إلغاء الطلب')),
              ),
            ],
          ),
    );
    if (confirmed != true || !mounted) return;
    await _act(() async {
      await _db
          .from('organizer_bookings')
          .update({'status': 'cancelled'})
          .eq('id', request['id'])
          .select()
          .single();
    });
  }

  Future<void> _load() async {
    if (mounted)
      setState(() {
        _loading = true;
        _error = null;
      });
    try {
      final user = _db.auth.currentUser;
      final events = await _db
          .from('organizer_events')
          .select()
          .eq('status', 'published')
          .order('starts_at');
      final requests =
          user == null
              ? <Map<String, dynamic>>[]
              : await _db
                  .from('organizer_bookings')
                  .select()
                  .eq('tourist_id', user.id)
                  .order('created_at', ascending: false);
      if (!mounted) return;
      setState(() {
        _events = events;
        _requests = requests;
      });
    } catch (_) {
      if (mounted)
        setState(
          () =>
              _error = t(
                'Could not load experiences. Check your connection and try again.',
                'تعذر تحميل التجارب. تحقق من الاتصال وحاول مجددًا.',
              ),
        );
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _act(Future<void> Function() action) async {
    if (_busy) return;
    setState(() => _busy = true);
    try {
      await action();
      await _load();
    } catch (_) {
      if (mounted)
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              t(
                'Request failed. Please try again.',
                'تعذر إتمام الطلب. حاول مجددًا.',
              ),
            ),
          ),
        );
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _book(Map<String, dynamic> event) async {
    if (!await SignInGate.require(
          context,
          en: 'Create an account to book this trip',
          ar: 'أنشئ حسابًا لحجز هذه الرحلة',
        ) ||
        !mounted) {
      return;
    }
    final name = await showDialog<String>(
      context: context,
      builder:
          (_) => _ParticipantDialog(
            initial:
                _db.auth.currentUser?.userMetadata?['full_name']?.toString() ??
                '',
            arabic: context.read<AppProvider>().isArabic,
          ),
    );
    if (name == null || !mounted) return;
    await _act(() async {
      await _db.from('organizer_bookings').insert({
        'event_id': event['id'],
        'display_name': name,
      });
    });
  }

  /// One tap to the organizer, with the trip and its date already written.
  Widget _whatsApp(Map<String, dynamic> event, {required bool booked}) {
    final phone = event['whatsapp']?.toString() ?? '';
    if (phone.isEmpty) return const SizedBox.shrink();
    final what = '${event['title']} (${_date(event['starts_at'])})';
    return Align(
      alignment: AlignmentDirectional.centerStart,
      child: Padding(
        padding: const EdgeInsets.only(bottom: 14),
        child: OutlinedButton.icon(
          onPressed:
              () => openLink(
                context,
                whatsAppLink(
                  phone,
                  booked
                      ? t(
                        tr('Hi, I booked {0} on TouRathi.', [what]),
                        'مرحبًا، حجزت $what عبر تراثي.',
                      )
                      : t(
                        tr('Hi, I have a question about {0} on TouRathi.', [what]),
                        'مرحبًا، لدي سؤال عن $what على تراثي.',
                      ),
                ),
              ),
          icon: const Icon(Icons.chat_outlined, size: 18),
          label: Text(t('Message on WhatsApp', 'راسل على واتساب')),
        ),
      ),
    );
  }

  String _date(dynamic value) {
    final date = DateTime.tryParse(value?.toString() ?? '')?.toLocal();
    if (date == null) return t('Date pending', 'الموعد قيد التحديد');
    return MaterialLocalizations.of(context).formatMediumDate(date) +
        ' · ' +
        MaterialLocalizations.of(
          context,
        ).formatTimeOfDay(TimeOfDay.fromDateTime(date));
  }

  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    final upcoming =
        _events
            .where(
              (e) =>
                  DateTime.tryParse(
                    e['starts_at'].toString(),
                  )?.isAfter(DateTime.now()) ??
                  false,
            )
            .toList();
    return Scaffold(
      appBar: AppBar(
        automaticallyImplyLeading: widget.onOpenMenu == null,
        leading: widget.onOpenMenu == null ? appBackLeading(context) : IconButton(
          tooltip: t('Open menu', 'فتح القائمة'),
          onPressed: widget.onOpenMenu,
          icon: const Icon(Icons.menu_rounded),
        ),
        title: Text(t('Experiences', 'التجارب')),
        actions: [
          IconButton(
            tooltip: t('Refresh', 'تحديث'),
            onPressed: _loading ? null : _load,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 760),
          child: RefreshIndicator(
            onRefresh: _load,
            child: ListView(
              physics: const AlwaysScrollableScrollPhysics(),
              padding: const EdgeInsets.fromLTRB(18, 12, 18, 32),
              children: [
                ClipRRect(
                  borderRadius: BorderRadius.circular(26),
                  child: Container(
                    constraints: const BoxConstraints(minHeight: 190),
                    decoration: const BoxDecoration(
                      color: Color(0xFF163C30),
                      image: DecorationImage(
                        image: AssetImage(
                          'assets/images/places/maan-wadi-rum.webp',
                        ),
                        fit: BoxFit.cover,
                      ),
                    ),
                    child: Container(
                      padding: const EdgeInsets.all(24),
                      decoration: const BoxDecoration(
                        gradient: LinearGradient(
                          begin: Alignment.bottomLeft,
                          end: Alignment.topRight,
                          colors: [
                            Color(0xF0153329),
                            Color(0xA0153329),
                            Color(0x30153329),
                          ],
                        ),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        mainAxisAlignment: MainAxisAlignment.end,
                        children: [
                          const Icon(
                            Icons.explore_rounded,
                            color: Color(0xFFF4C779),
                            size: 28,
                          ),
                          const SizedBox(height: 10),
                          Text(
                            t(
                              'Explore local experiences',
                              'اكتشف التجارب المحلية',
                            ),
                            style: const TextStyle(
                              color: Colors.white,
                              fontFamily: AppTypography.displayFont, fontFamilyFallback: AppTypography.displayFallback, fontSize: 27,
                              fontWeight: FontWeight.w800,
                            ),
                          ),
                          const SizedBox(height: 5),
                          Text(
                            t(
                              'Discover upcoming trips and events with Jordanian organizers.',
                              'اكتشف الرحلات والفعاليات القادمة مع المنظمين في الأردن.',
                            ),
                            style: const TextStyle(
                              color: Colors.white70,
                              height: 1.35,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: 18),
                Wrap(
                  spacing: 8,
                  children: [
                    ChoiceChip(
                      label: Text(t('Discover', 'اكتشف')),
                      selected: !_requestsOnly,
                      onSelected: (_) => setState(() => _requestsOnly = false),
                    ),
                    ChoiceChip(
                      label: Text(t('My requests', 'طلباتي')),
                      selected: _requestsOnly,
                      onSelected: (_) => setState(() => _requestsOnly = true),
                    ),
                  ],
                ),
                const SizedBox(height: 18),
                if (_loading || _busy) const LinearProgressIndicator(),
                if (_error != null)
                  Card(
                    child: ListTile(
                      title: Text(_error!),
                      trailing: TextButton(
                        onPressed: _load,
                        child: Text(t('Retry', 'إعادة المحاولة')),
                      ),
                    ),
                  ),
                if (!_loading &&
                    _error == null &&
                    (_requestsOnly ? _requests.isEmpty : upcoming.isEmpty))
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 24),
                    child: Column(
                      children: [
                        const Icon(Icons.event_available_outlined, size: 44),
                        const SizedBox(height: 10),
                        Text(
                          _requestsOnly
                              ? t(
                                'You have no booking requests yet.',
                                'لا توجد طلبات حجز بعد.',
                              )
                              : t(
                                'No upcoming experiences are published yet.',
                                'لم تُنشر تجارب قادمة بعد.',
                              ),
                        ),
                      ],
                    ),
                  ),
                if (!_loading &&
                    _error == null &&
                    !_requestsOnly &&
                    upcoming.isEmpty)
                  ExamplePreview(
                    arabic: context.read<AppProvider>().isArabic,
                    message: t(
                      'What organizers can offer here',
                      'ما الذي يمكن للمنظمين تقديمه هنا',
                    ),
                    tapLabel: t('See the place', 'شاهد المكان'),
                    items: [
                      ExampleItem(
                        photo: Heritage.rum,
                        title: 'Desert camp and stargazing',
                        titleAr: 'مخيم صحراوي ومشاهدة النجوم',
                        detail: 'Wadi Rum',
                        detailAr: 'وادي رم',
                        onTap: () => context.push('/place/maan-wadi-rum'),
                      ),
                      ExampleItem(
                        photo: Heritage.cardo,
                        title: 'Guided walk through Roman Jerash',
                        titleAr: 'جولة مع مرشد في جرش الرومانية',
                        detail: 'Jerash',
                        detailAr: 'جرش',
                        onTap: () => context.push('/place/jerash-roman-city'),
                      ),
                      ExampleItem(
                        photo: Heritage.dana,
                        title: 'Nature hike with a local guide',
                        titleAr: 'مسير في الطبيعة مع مرشد محلي',
                        detail: 'Dana Biosphere Reserve',
                        detailAr: 'محمية ضانا للمحيط الحيوي',
                        onTap: () => context.push('/place/tafilah-dana'),
                      ),
                    ],
                  ),
                if (!_requestsOnly)
                  for (final e in upcoming) ...[
                    _ExperienceCard(
                      title: e['title'].toString(),
                      destination: e['destination'].toString(),
                      description: e['description']?.toString() ?? '',
                      date: _date(e['starts_at']),
                      price: '${e['price_jod']} JOD',
                      action:
                          switch (_requests
                              .where((r) => r['event_id'] == e['id'])
                              .firstOrNull?['status']) {
                            null => t('Request booking', 'طلب حجز'),
                            'cancelled' => t(
                              'You cancelled this request',
                              'ألغيت هذا الطلب',
                            ),
                            'rejected' => t(
                              'Request declined',
                              'تم رفض الطلب',
                            ),
                            _ => t('Request recorded', 'تم تسجيل الطلب'),
                          },
                      onTap:
                          _busy ||
                                  _requests.any((r) => r['event_id'] == e['id'])
                              ? null
                              : () => _book(e),
                    ),
                    _whatsApp(e, booked: false),
                  ],
                if (_requestsOnly)
                  for (final r in _requests) ...[
                    Card(
                      child: ListTile(
                        leading: const CircleAvatar(
                          child: Icon(Icons.confirmation_number_outlined),
                        ),
                        title: Text(
                          _events
                                  .where((e) => e['id'] == r['event_id'])
                                  .map((e) => e['title'].toString())
                                  .firstOrNull ??
                              t('Experience', 'تجربة'),
                        ),
                        subtitle: Text(r['status'].toString()),
                        trailing:
                            ['pending', 'confirmed'].contains(r['status'])
                                ? TextButton(
                                  onPressed:
                                      _busy
                                          ? null
                                          : () => _cancel(r),
                                  child: Text(t('Cancel', 'إلغاء')),
                                )
                                : null,
                      ),
                    ),
                    if (_events.where((e) => e['id'] == r['event_id']).firstOrNull
                        case final e?)
                      _whatsApp(e, booked: true),
                  ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _ExperienceCard extends StatelessWidget {
  const _ExperienceCard({
    required this.title,
    required this.destination,
    required this.description,
    required this.date,
    required this.price,
    required this.action,
    required this.onTap,
  });
  final String title, destination, description, date, price, action;
  final VoidCallback? onTap;
  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Card(
      margin: const EdgeInsets.only(bottom: 14),
      clipBehavior: Clip.antiAlias,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(22),
        side: BorderSide(color: colors.outlineVariant),
      ),
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                CircleAvatar(
                  backgroundColor: colors.primaryContainer,
                  child: Icon(
                    Icons.landscape_outlined,
                    color: colors.onPrimaryContainer,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    title,
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      fontWeight: FontWeight.w800,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Wrap(
              spacing: 8,
              runSpacing: 6,
              children: [
                _InfoPill(icon: Icons.place_outlined, text: destination),
                _InfoPill(icon: Icons.calendar_today_outlined, text: date),
                _InfoPill(icon: Icons.payments_outlined, text: price),
              ],
            ),
            if (description.isNotEmpty) ...[
              const SizedBox(height: 12),
              Text(
                description,
                style: Theme.of(
                  context,
                ).textTheme.bodyMedium?.copyWith(height: 1.4),
              ),
            ],
            const SizedBox(height: 14),
            Align(
              alignment: AlignmentDirectional.centerEnd,
              child: FilledButton.icon(
                onPressed: onTap,
                icon: const Icon(Icons.event_available_outlined),
                label: Text(action),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _InfoPill extends StatelessWidget {
  const _InfoPill({required this.icon, required this.text});
  final IconData icon;
  final String text;
  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
    decoration: BoxDecoration(
      color: Theme.of(context).colorScheme.surfaceContainerHighest,
      borderRadius: BorderRadius.circular(20),
    ),
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 16),
        const SizedBox(width: 5),
        Flexible(
          child: Text(text, style: Theme.of(context).textTheme.labelMedium),
        ),
      ],
    ),
  );
}

class _ParticipantDialog extends StatefulWidget {
  const _ParticipantDialog({required this.initial, required this.arabic});
  final String initial;
  final bool arabic;
  @override
  State<_ParticipantDialog> createState() => _ParticipantDialogState();
}

class _ParticipantDialogState extends State<_ParticipantDialog> {
  late final TextEditingController _name = TextEditingController(
    text: widget.initial,
  );
  final _form = GlobalKey<FormState>();
  @override
  void dispose() {
    _name.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(widget.arabic ? 'طلب حجز' : tr('Request a booking')),
    content: Form(
      key: _form,
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(
            widget.arabic
                ? 'سيُشارك اسمك مع المنظم. لا يتم تحصيل أي دفعة الآن.'
                : tr('Your name will be shared with the organizer. No payment is collected now.'),
          ),
          TextFormField(
            controller: _name,
            maxLength: 120,
            decoration: InputDecoration(
              labelText: widget.arabic ? 'اسم المشارك' : tr('Participant name'),
            ),
            validator:
                (v) =>
                    (v ?? '').trim().length < 2
                        ? (widget.arabic ? 'أدخل اسمك' : tr('Enter your name'))
                        : null,
          ),
        ],
      ),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: Text(widget.arabic ? 'رجوع' : tr('Back')),
      ),
      FilledButton(
        onPressed: () {
          if (_form.currentState!.validate())
            Navigator.pop(context, _name.text.trim());
        },
        child: Text(widget.arabic ? 'إرسال الطلب' : tr('Send request')),
      ),
    ],
  );
}
