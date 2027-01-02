import 'dart:async';

import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/sign_in_gate.dart';
import '../../core/i18n/translate.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/app_back_leading.dart';
import '../../core/words.dart';
import '../social/social_repository.dart';
import '../social/social_widgets.dart';

/// Something that happened to the person's orders, bookings, shop or chats.
/// The database writes them; see the migration "ratings_codes_notices".
class Notice {
  Notice.fromJson(Map<String, dynamic> j)
    : id = '${j['id']}',
      kind = '${j['kind']}',
      ref = '${j['ref'] ?? ''}',
      detail = '${j['detail'] ?? ''}',
      at = DateTime.parse('${j['created_at']}').toLocal(),
      unread = j['read_at'] == null;
  final String id, kind, ref, detail;
  final DateTime at;
  final bool unread;

  IconData get icon => switch (kind.split('_').first) {
    'order' => Icons.shopping_bag_outlined,
    'meal' => Icons.dinner_dining_outlined,
    'trip' => Icons.event_available_outlined,
    'review' => Icons.star_outline_rounded,
    'message' => Icons.forum_outlined,
    _ => Icons.storefront_outlined,
  };

  String title(BuildContext context) => switch (kind) {
    'order_new' => context.say('You have a new order', 'لديك طلب جديد'),
    'order_accepted' => context.say(
      'The seller accepted your order',
      'قبل البائع طلبك',
    ),
    'order_rejected' => context.say(
      'The seller declined your order',
      'رفض البائع طلبك',
    ),
    'order_cancelled' => context.say(
      'The buyer cancelled an order',
      'ألغى المشتري طلبًا',
    ),
    'order_fulfilled' => context.say(
      'Your order was delivered. How was it?',
      'تم تسليم طلبك. كيف كان؟',
    ),
    'meal_new' => context.say(
      'Someone wants to eat at your home',
      'أحدهم يرغب بتناول وجبة في بيتك',
    ),
    'meal_confirmed' => context.say(
      'Your meal is confirmed',
      'تم تأكيد وجبتك',
    ),
    'meal_declined' => context.say(
      'The cook cannot host you this time',
      'لا يستطيع الطاهي استضافتك هذه المرة',
    ),
    'meal_cancelled' => context.say(
      'A guest cancelled a meal',
      'ألغى ضيف حجز وجبة',
    ),
    'trip_new' => context.say(
      'Someone booked your trip',
      'حجز أحدهم مكانًا في رحلتك',
    ),
    'trip_confirmed' => context.say(
      'Your trip is confirmed',
      'تم تأكيد رحلتك',
    ),
    'trip_rejected' => context.say(
      'The organizer declined your booking',
      'رفض المنظم حجزك',
    ),
    'trip_cancelled' => context.say(
      'A traveler cancelled a booking',
      'ألغى مسافر حجزًا',
    ),
    'review_new' => context.say(
      'You have a new rating',
      'لديك تقييم جديد',
    ),
    'message' => context.say('You have a new message', 'لديك رسالة جديدة'),
    'shop_approved' => context.say(
      'Your shop is approved. Buyers can see it now.',
      'تمت الموافقة على متجرك. يراه المشترون الآن.',
    ),
    'cook_approved' => context.say(
      'Your cook page is approved. Guests can see it now.',
      'تمت الموافقة على صفحتك كطاهٍ. يراها الضيوف الآن.',
    ),
    'shop_rejected' || 'cook_rejected' => context.say(
      'Your page was not approved. Check the details and send it again.',
      'لم تتم الموافقة على صفحتك. راجع التفاصيل وأرسلها مجددًا.',
    ),
    _ => context.say('Something new for you', 'جديد من أجلك'),
  };

  /// The page that shows more.
  String get route => switch (kind) {
    'message' => '/chat/$ref',
    'order_accepted' ||
    'order_rejected' ||
    'order_fulfilled' => '/marketplace?tab=orders',
    'meal_confirmed' || 'meal_declined' => '/food?tab=reservations',
    'trip_confirmed' || 'trip_rejected' => '/travel-wallet',
    'trip_new' || 'trip_cancelled' => '/organizer',
    _ => '/seller',
  };
}

/// Counts what is unread. One clock for the whole app, and only while a bell
/// is on the screen and someone is signed in.
class NoticeCenter extends ChangeNotifier {
  NoticeCenter._();
  static final instance = NoticeCenter._();

  int unread = 0;

  /// The newest notice that came in while the app was open.
  Notice? fresh;
  String? _newest, _person;
  Timer? _clock;
  int _bells = 0;

  void attach() {
    if (_bells++ == 0) {
      _clock = Timer.periodic(const Duration(seconds: 30), (_) => check());
    }
    unawaited(check());
  }

  void detach() {
    if (--_bells == 0) _clock?.cancel();
  }

  Future<List<Notice>> list() async => [
    for (final r in await Supabase.instance.client
        .from('notices')
        .select()
        .order('created_at', ascending: false)
        .limit(100))
      Notice.fromJson(r),
  ];

  Future<void> check() async {
    final me = SignInGate.userId;
    if (me != _person) {
      _person = me;
      _newest = null;
      unread = 0;
      notifyListeners();
    }
    if (me == null) return;
    try {
      final rows = await Supabase.instance.client
          .from('notices')
          .select()
          .isFilter('read_at', null)
          .order('created_at', ascending: false)
          .limit(50);
      if (me != SignInGate.userId) return;
      unread = rows.length;
      final latest = rows.isEmpty ? null : Notice.fromJson(rows.first);
      final stamp = latest == null ? '' : '${latest.id}${latest.at}';
      // Nothing pops up for what was already waiting when the app opened.
      fresh =
          _newest != null && latest != null && stamp != _newest ? latest : null;
      _newest = stamp;
      notifyListeners();
      fresh = null;
    } catch (_) {
      // Without a connection the old number stays.
    }
  }

  Future<void> markRead({String? id}) async {
    var change = Supabase.instance.client
        .from('notices')
        .update({'read_at': DateTime.now().toUtc().toIso8601String()})
        .isFilter('read_at', null);
    if (id != null) change = change.eq('id', id);
    await change;
    await check();
  }
}

/// The bell for top bars, with the number of unread notices.
class NoticeBell extends StatefulWidget {
  const NoticeBell({super.key, this.color});
  final Color? color;
  @override
  State<NoticeBell> createState() => _NoticeBellState();
}

class _NoticeBellState extends State<NoticeBell> with WidgetsBindingObserver {
  final _center = NoticeCenter.instance;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _center.addListener(_changed);
    _center.attach();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _center
      ..removeListener(_changed)
      ..detach();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) unawaited(_center.check());
  }

  void _changed() {
    if (!mounted) return;
    setState(() {});
    final news = _center.fresh;
    // Only the page in front speaks.
    if (news == null || !(ModalRoute.of(context)?.isCurrent ?? true)) return;
    ScaffoldMessenger.maybeOf(context)
      ?..hideCurrentSnackBar()
      ..showSnackBar(
        SnackBar(
          content: Text('${news.title(context)}\n${news.detail}'.trim()),
          action: SnackBarAction(
            label: context.say('Open', 'فتح'),
            onPressed: () => openNotice(context, news),
          ),
        ),
      );
  }

  @override
  Widget build(BuildContext context) =>
      SignInGate.signedIn
          ? IconButton(
            key: const Key('notice_bell'),
            tooltip: context.say('Notifications', 'الإشعارات'),
            onPressed: () => context.push('/notices'),
            icon: Badge(
              isLabelVisible: _center.unread > 0,
              label: Text('${_center.unread}'),
              child: Icon(
                Icons.notifications_none_rounded,
                color: widget.color,
              ),
            ),
          )
          : const SizedBox.shrink();
}

void openNotice(BuildContext context, Notice n) {
  if (!context.mounted) return;
  context.push(n.route);
  unawaited(NoticeCenter.instance.markRead(id: n.id).catchError((_) {}));
}

class NoticesScreen extends StatefulWidget {
  const NoticesScreen({super.key});
  @override
  State<NoticesScreen> createState() => _NoticesScreenState();
}

class _NoticesScreenState extends State<NoticesScreen> {
  List<Notice>? _notices;
  Object? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final all = await NoticeCenter.instance.list();
      if (mounted) {
        setState(() {
          _notices = all;
          _error = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Future<void> _allRead() async {
    try {
      await NoticeCenter.instance.markRead();
      await _load();
    } catch (e) {
      if (mounted) socialFailure(context, e);
    }
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final all = _notices ?? const <Notice>[];
    return Scaffold(
      appBar: AppBar(
        leading: appBackLeading(context),
        title: Text(context.say('Notifications', 'الإشعارات')),
        actions: [
          if (all.any((n) => n.unread))
            TextButton(
              key: const Key('notices_read'),
              onPressed: _allRead,
              child: Text(context.say('Mark all as read', 'تعليم الكل كمقروء')),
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
              padding: const EdgeInsets.fromLTRB(14, 8, 14, 30),
              children: [
                if (_error != null)
                  SocialRepository.notInstalled(_error!)
                      ? Text(
                        ar
                            ? 'الإشعارات لم تُفعّل بعد.'
                            : tr('Notifications are not switched on yet.'),
                      )
                      : SocialRetry(error: _error!, onRetry: _load)
                else if (_notices == null)
                  const LinearProgressIndicator()
                else if (all.isEmpty)
                  SocialEmpty(
                    icon: Icons.notifications_none_rounded,
                    title: context.say('Nothing new', 'لا جديد'),
                    detail: context.say(
                      'Orders, bookings and messages show up here.',
                      'تظهر هنا الطلبات والحجوزات والرسائل.',
                    ),
                  ),
                for (final n in all)
                  ListTile(
                    key: ValueKey(n.id),
                    leading: Badge(
                      isLabelVisible: n.unread,
                      child: Icon(n.icon),
                    ),
                    title: Text(
                      n.title(context),
                      style: TextStyle(
                        fontWeight:
                            n.unread ? FontWeight.w700 : FontWeight.w400,
                      ),
                    ),
                    subtitle: Text(
                      [
                        if (n.detail.isNotEmpty) n.detail,
                        timeAgo(n.at, ar),
                      ].join(' · '),
                    ),
                    onTap: () {
                      openNotice(context, n);
                    },
                  ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
