import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../core/providers/app_provider.dart';
import '../../core/services/device_location.dart';
import 'ar_experience.dart';
import 'ar_launcher.dart';
import 'ar_platform.dart';
import 'ar_widgets.dart';

/// Lists the monuments that can be seen in AR and how far away they are.
class ArHubScreen extends StatefulWidget {
  const ArHubScreen({super.key, this.siteId});

  /// Monument to show first, for example after tapping an alert.
  final String? siteId;

  @override
  State<ArHubScreen> createState() => _ArHubScreenState();
}

class _ArHubScreenState extends State<ArHubScreen> {
  LatLng? _here;
  bool _locating = false, _alerts = false, _changingAlerts = false;
  ArSupport _support = ArSupport.unknown;
  bool _reading = true;

  /// The chosen governorate's English name, or null for all of them.
  String? _only;

  @override
  void initState() {
    super.initState();
    _prepare();
    _read();
  }

  Future<void> _read() async {
    try {
      await ArCatalog.load();
    } catch (_) {
      // The list stays empty, and the screen says so.
    }
    if (mounted) setState(() => _reading = false);
  }

  Future<void> _prepare() async {
    final support = await ArPlatform.support();
    final alerts = await ArPlatform.alertsEnabled();
    if (!mounted) return;
    setState(() {
      _support = support;
      _alerts = alerts;
    });
    if (!ArPlatform.android) return;
    final here = await ArLauncher.quietPosition();
    if (mounted && here != null) setState(() => _here = here);
  }

  void _say(String text) =>
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(text)));

  Future<void> _locate(bool ar) async {
    setState(() => _locating = true);
    try {
      final here = await ArLauncher.locate();
      if (mounted) setState(() => _here = here);
    } on DeviceLocationError catch (error) {
      if (mounted) {
        _say(switch (error) {
          DeviceLocationError.servicesOff =>
            ar
                ? 'شغّل خدمة الموقع في الهاتف.'
                : "Turn on the phone's location.",
          DeviceLocationError.permissionDenied =>
            ar
                ? 'اسمح بالموقع لمعرفة أقرب معلم.'
                : 'Allow location to find the nearest monument.',
          DeviceLocationError.permissionBlocked =>
            ar
                ? 'الموقع محظور. اسمح به من إعدادات الهاتف.'
                : "Location is blocked. Allow it in the phone's Settings.",
        });
      }
    } catch (_) {
      if (mounted) {
        _say(
          ar
              ? 'تعذر تحديد موقعك. حاول في مكان مكشوف.'
              : 'Your location could not be found. Try again outdoors.',
        );
      }
    } finally {
      if (mounted) setState(() => _locating = false);
    }
  }

  Future<void> _setAlerts(bool on, bool ar, List<ArExperience> items) async {
    if (on) {
      final agreed = await showDialog<bool>(
        context: context,
        builder:
            (dialog) => AlertDialog(
              title: Text(ar ? 'تنبيهات قرب المعالم' : 'Alerts near monuments'),
              content: Text(
                ar
                    ? 'لينبهك تراثي والتطبيق مغلق، اختر "السماح طوال الوقت" للموقع عندما يسألك أندرويد. يراقب الهاتف مواقع المعالم بنفسه، ولا يُرسل موقعك إلى تراثي. يمكنك إيقافها في أي وقت.'
                    : 'To alert you while the app is closed, choose "Allow all the time" for location when Android asks. The phone watches for the monuments itself, and your location is not sent to TouRathi. You can turn this off at any time.',
              ),
              actions: [
                TextButton(
                  onPressed: () => Navigator.pop(dialog, false),
                  child: Text(ar ? 'ليس الآن' : 'Not now'),
                ),
                FilledButton(
                  onPressed: () => Navigator.pop(dialog, true),
                  child: Text(ar ? 'متابعة' : 'Continue'),
                ),
              ],
            ),
      );
      if (agreed != true || !mounted) return;
    }
    setState(() => _changingAlerts = true);
    if (on) {
      final result = await ArPlatform.enableAlerts(items);
      if (!mounted) return;
      _alerts = result == ArAlertResult.on;
      if (!_alerts) {
        _say(
          result == ArAlertResult.denied
              ? (ar
                  ? 'تحتاج التنبيهات إلى إذن الإشعارات والموقع طوال الوقت.'
                  : 'Alerts need notifications and location allowed all the time.')
              : (ar
                  ? 'تعذر تشغيل التنبيهات. تأكد من تشغيل الموقع.'
                  : 'Alerts could not be turned on. Check that location is on.'),
        );
      }
    } else {
      await ArPlatform.disableAlerts();
      _alerts = false;
    }
    if (mounted) setState(() => _changingAlerts = false);
  }

  @override
  Widget build(BuildContext context) {
    final ar = context.watch<AppProvider>().isArabic;
    final small = Theme.of(context).textTheme.bodySmall;
    return Scaffold(
      appBar: AppBar(
        title: Text(ar ? 'الواقع المعزز في الموقع' : 'AR at the sites'),
      ),
      body: ArCatalogBuilder(
        builder: (context, items) {
          final here = _here;
          final sorted = [...items]..sort((a, b) {
            if (a.id == widget.siteId) return -1;
            if (b.id == widget.siteId) return 1;
            if (here == null) return 0;
            return a.metresFrom(here).compareTo(b.metresFrom(here));
          });
          return ListView(
            padding: const EdgeInsets.all(20),
            children: [
              Text(
                ar
                    ? 'وجّه الكاميرا نحو معلم مدعوم ليتعرف تراثي على موضعه تلقائيًا. تتوفر نماذج ثلاثية الأبعاد للمعالم الأخرى حتى تكتمل خرائط التعرف عليها.'
                    : 'Point your camera at a supported monument. TouRathi finds its position automatically. Other monuments offer 3D previews until their recognition maps are ready.',
                style: const TextStyle(fontSize: 16, height: 1.5),
              ),
              if (_support == ArSupport.unsupported) ...[
                const SizedBox(height: 12),
                Text(
                  ArPlatform.android
                      ? (ar
                          ? 'لا يدعم هذا الهاتف الواقع المعزز، لكن النماذج ثلاثية الأبعاد تعمل عليه.'
                          : "This phone can't run AR, but the 3D models work.")
                      : (ar
                          ? 'يعمل الواقع المعزز والنماذج في تطبيق تراثي على أندرويد.'
                          : 'AR and the 3D models work in the TouRathi app on Android.'),
                  key: const Key('ar_unsupported'),
                  style: TextStyle(color: Theme.of(context).colorScheme.error),
                ),
              ],
              const SizedBox(height: 14),
              Align(
                alignment: AlignmentDirectional.centerStart,
                child: TextButton.icon(
                  key: const Key('ar_locate'),
                  onPressed: _locating ? null : () => _locate(ar),
                  icon: const Icon(Icons.my_location_rounded),
                  label: Text(
                    _locating
                        ? (ar ? 'جارٍ تحديد موقعك…' : 'Finding you…')
                        : (ar ? 'هل أنا قريب من معلم؟' : 'Am I near one?'),
                  ),
                ),
              ),
              if (ArPlatform.android)
                SwitchListTile(
                  key: const Key('ar_alerts'),
                  contentPadding: EdgeInsets.zero,
                  value: _alerts,
                  onChanged:
                      _changingAlerts || items.isEmpty
                          ? null
                          : (on) => _setAlerts(on, ar, items),
                  title: Text(
                    ar
                        ? 'نبّهني قرب هذه المعالم'
                        : 'Alert me near these monuments',
                  ),
                  subtitle: Text(
                    ar
                        ? 'قد يصل التنبيه بعد بضع دقائق من وصولك'
                        : 'An alert can take a few minutes after you arrive',
                  ),
                ),
              const SizedBox(height: 6),
              ArGovernorateFilter(
                of: items,
                selected: _only,
                onSelected: (name) => setState(() => _only = name),
              ),
              if (items.isEmpty)
                Padding(
                  padding: const EdgeInsets.symmetric(vertical: 18),
                  child: Text(
                    _reading
                        ? (ar ? 'جارٍ تحميل المعالم…' : 'Loading monuments…')
                        : (ar
                            ? 'تعذر تحميل قائمة المعالم.'
                            : 'The list of monuments could not be loaded.'),
                    key: const Key('ar_no_monuments'),
                  ),
                ),
              if (items.isEmpty && !_reading)
                Align(
                  alignment: AlignmentDirectional.centerStart,
                  child: TextButton(
                    onPressed: () {
                      setState(() => _reading = true);
                      _read();
                    },
                    child: Text(ar ? 'أعد المحاولة' : 'Try again'),
                  ),
                ),
              for (final e in sorted.where(
                (e) => ArGovernorateFilter.shows(e, _only),
              )) ...[
                ArExperienceCard(
                  key: ValueKey(e.id),
                  experience: e,
                  simulationOnly: false,
                  metresAway: here == null ? null : e.metresFrom(here),
                  highlighted: e.id == widget.siteId,
                ),
                const SizedBox(height: 14),
              ],
              const Divider(height: 32),
              Text(
                ar
                    ? 'يستخدم الواقع المعزز خدمات Google Play للواقع المعزز، وتعالج Google بياناتها وفق سياسة الخصوصية. تبقى صور الكاميرا التي يحللها تراثي على هاتفك.'
                    : 'AR uses Google Play Services for AR, and Google handles its data under its privacy policy. The camera images TouRathi analyses stay on your phone.',
                style: small,
              ),
              Wrap(
                children: [
                  TextButton(
                    onPressed:
                        () => launchUrl(
                          Uri.parse(
                            'https://support.google.com/ar?p=how-google-play-services-for-ar-handles-your-data',
                          ),
                          mode: LaunchMode.externalApplication,
                        ),
                    child: Text(ar ? 'خصوصية Google AR' : 'Google AR privacy'),
                  ),
                  TextButton(
                    key: const Key('ar_demo_link'),
                    onPressed: () => context.push('/ar-demo'),
                    child: Text(
                      ar
                          ? 'عرض صورة على أي سطح'
                          : 'Picture demo for any surface',
                    ),
                  ),
                ],
              ),
            ],
          );
        },
      ),
    );
  }
}
