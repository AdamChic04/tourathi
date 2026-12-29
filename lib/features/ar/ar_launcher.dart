import 'package:flutter/material.dart';
import 'package:geolocator/geolocator.dart';
import 'package:latlong2/latlong.dart';

import '../../core/services/device_location.dart';
import 'ar_experience.dart';
import 'ar_package_store.dart';
import 'ar_platform.dart';
import 'immersive_visit.dart';

/// Shared "open this monument" steps: download, support and distance checks.
class ArLauncher {
  ArLauncher._();

  static ArPackageStore store = ArPackageStore();
  static Future<LatLng> Function() locate = DeviceLocation.locate;

  /// Position without ever showing a permission question. Null when the
  /// visitor has not already allowed location.
  static Future<LatLng?> Function() quietPosition = _quietPosition;

  static Future<LatLng?> _quietPosition() async {
    try {
      final allowed = await Geolocator.checkPermission();
      if (allowed != LocationPermission.always &&
          allowed != LocationPermission.whileInUse) {
        return null;
      }
      final p = await Geolocator.getCurrentPosition(
        locationSettings: const LocationSettings(
          accuracy: LocationAccuracy.medium,
          timeLimit: Duration(seconds: 12),
        ),
      );
      return LatLng(p.latitude, p.longitude);
    } catch (_) {
      return null;
    }
  }

  static Future<String?> _files(BuildContext context, ArExperience e, bool ar) async {
    final ready = await store.ready(e);
    if (ready != null || !context.mounted) return ready;
    final progress = ValueNotifier<double>(0);
    final navigator = Navigator.of(context, rootNavigator: true);
    showDialog<void>(
      context: context,
      barrierDismissible: false,
      builder:
          (_) => PopScope(
            canPop: false,
            child: AlertDialog(
              title: Text(ar ? 'جارٍ تنزيل النموذج' : 'Downloading the model'),
              content: ValueListenableBuilder(
                valueListenable: progress,
                builder: (_, value, __) => LinearProgressIndicator(value: value),
              ),
            ),
          ),
    );
    try {
      return await store.fetch(e, onProgress: (v) => progress.value = v);
    } on ArDownloadException {
      if (context.mounted) {
        _say(
          context,
          ar
              ? 'تعذر تنزيل النموذج. تحقق من الاتصال وحاول مجددًا.'
              : 'The model could not be downloaded. Check your connection and try again.',
        );
      }
      return null;
    } finally {
      navigator.pop();
    }
  }

  static void _say(BuildContext context, String text) => ScaffoldMessenger.of(
    context,
  ).showSnackBar(SnackBar(content: Text(text)));

  static Future<void> openViewer(BuildContext context, ArExperience e, bool ar) async {
    if (ImmersiveVisit.supports(e)) return _openSimulation(context, e, ar);
    if (!ArPlatform.android) return _needsAndroid(context, ar);
    final files = await _files(context, e, ar);
    if (files == null) return;
    final opened = await ArPlatform.open(e, files, arabic: ar, viewer: true);
    if (!opened && context.mounted) {
      _say(context, ar ? 'تعذر فتح النموذج.' : 'The model could not be opened.');
    }
  }

  static void _needsAndroid(BuildContext context, bool ar) => _say(
    context,
    ar
        ? 'تحتاج هذه الميزة إلى تطبيق تراثي على هاتف أندرويد.'
        : 'This needs the TouRathi app on an Android phone.',
  );

  static Future<void> _openSimulation(BuildContext context, ArExperience e, bool ar) async {
    await Navigator.of(context).push<void>(MaterialPageRoute(
      builder: (_) => ImmersiveVisit(experience: e, arabic: ar),
    ));
  }

  static Future<void> openAr(BuildContext context, ArExperience e, bool ar) async {
    if (ImmersiveVisit.supports(e)) {
      // Camera-free exploration is the primary experience. Existing on-site
      // recognition is still offered as a separate choice where supported.
      if (!ArPlatform.android || !e.hasAutomaticMap) {
        return _openSimulation(context, e, ar);
      }
      final mode = await showModalBottomSheet<String>(
        context: context,
        builder: (sheet) => SafeArea(
          child: Padding(
            padding: const EdgeInsets.symmetric(vertical: 16),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                ListTile(
                  leading: const Icon(Icons.explore_outlined),
                  title: Text(ar ? 'زيارة افتراضية' : 'Virtual visit'),
                  subtitle: Text(ar ? 'تجوّل في الماضي من أي مكان دون الكاميرا' : 'Walk through history from anywhere, without the camera'),
                  onTap: () => Navigator.pop(sheet, 'simulation'),
                ),
                ListTile(
                  leading: const Icon(Icons.view_in_ar_outlined),
                  title: Text(ar ? 'واقع معزز في الموقع' : 'Live AR at the monument'),
                  subtitle: Text(ar ? 'شاهد إعادة البناء في موقعها الحقيقي' : 'See the reconstruction anchored at the real site'),
                  onTap: () => Navigator.pop(sheet, 'live'),
                ),
              ],
            ),
          ),
        ),
      );
      if (!context.mounted || mode == null) return;
      if (mode == 'simulation') return _openSimulation(context, e, ar);
    }
    if (!ArPlatform.android) return _needsAndroid(context, ar);
    // Do not request a camera or location for a model without a reference map.
    if (!e.hasAutomaticMap) return openViewer(context, e, ar);
    if (await ArPlatform.support() == ArSupport.unsupported) {
      if (!context.mounted) return;
      return _choose(
        context,
        e,
        ar,
        title: ar ? 'هاتفك لا يدعم الواقع المعزز' : "This phone can't run AR",
        message:
            ar
                ? 'لا يدعم هذا الهاتف خدمات Google للواقع المعزز. يمكنك استكشاف النموذج ثلاثي الأبعاد بدلًا من ذلك.'
                : "Google's AR service doesn't support this phone. You can explore the 3D model instead.",
      );
    }
    double? away;
    try {
      away = e.metresFrom(await locate());
    } catch (_) {
      // No location: the visitor can say whether they are there.
    }
    if (!context.mounted) return;
    if (away != null && away <= e.alertRadius + 100) {
      return _start(context, e, ar, test: false);
    }
    // Between high walls and cliffs a phone can be a kilometre wrong, so close
    // by the visitor decides, not the phone.
    final close = away != null && away <= 1500;
    final elsewhere =
        ar
            ? 'لا تتطابق إعادة البناء إلا مع المعلم الحقيقي. في مكان آخر يمكنك استكشاف النموذج أو تجربة الكاميرا فقط.'
            : 'The reconstruction only lines up with the real monument. Anywhere else, explore the 3D model or just try out the camera.';
    return _choose(
      context,
      e,
      ar,
      title:
          close
              ? e.name(ar)
              : away == null
              ? (ar ? 'هل أنت عند المعلم؟' : 'Are you at the monument?')
              : (ar
                  ? 'أنت على بعد ${arDistance(away, ar)}'
                  : "You're ${arDistance(away, ar)} away"),
      message:
          close
              ? '${ar ? 'يحدّد هاتفك موقعك على بعد ${arDistance(away, ar)}. كثيرًا ما يخطئ الهاتف بين الجدران العالية والمنحدرات. هل أنت عند المعلم؟' : 'Your phone places you ${arDistance(away, ar)} away. Phones are often wrong between high walls and cliffs. Are you at the monument?'}\n\n$elsewhere'
              : elsewhere,
      camera: true,
      atSite: away == null || close,
    );
  }

  static Future<void> _choose(
    BuildContext context,
    ArExperience e,
    bool ar, {
    required String title,
    required String message,
    bool camera = false,
    bool atSite = false,
  }) async {
    final choice = await showDialog<String>(
      context: context,
      builder:
          (dialog) => AlertDialog(
            title: Text(title),
            content: Text(message),
            actions: [
              if (atSite)
                TextButton(
                  onPressed: () => Navigator.pop(dialog, 'site'),
                  child: Text(ar ? 'نعم، أنا هنا' : "Yes, I'm here"),
                ),
              if (camera)
                TextButton(
                  onPressed: () => Navigator.pop(dialog, 'test'),
                  child: Text(ar ? 'جرّب الكاميرا' : 'Try the camera'),
                ),
              FilledButton(
                onPressed: () => Navigator.pop(dialog, 'viewer'),
                child: Text(ar ? 'النموذج ثلاثي الأبعاد' : 'Open 3D model'),
              ),
            ],
          ),
    );
    if (choice == null || !context.mounted) return;
    if (choice == 'viewer') return openViewer(context, e, ar);
    return _start(context, e, ar, test: choice == 'test');
  }

  static Future<void> _start(
    BuildContext context,
    ArExperience e,
    bool ar, {
    required bool test,
  }) async {
    final files = await _files(context, e, ar);
    if (files == null) return;
    final opened = await ArPlatform.open(
      e,
      files,
      arabic: ar,
      viewer: false,
      test: test,
    );
    if (!opened && context.mounted) {
      _say(context, ar ? 'تعذر فتح الواقع المعزز.' : 'AR could not be opened.');
    }
  }
}
