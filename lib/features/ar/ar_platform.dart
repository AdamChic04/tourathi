import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';

import 'ar_experience.dart';

enum ArSupport { supported, unsupported, unknown }

enum ArAlertResult { on, denied, failed }

/// Bridge to the Android AR code.
class ArPlatform {
  ArPlatform._();

  static const channel = MethodChannel('tourathi/petra_ar');

  /// Monument opened from a notification, waiting for the app to show it.
  static final openedSite = ValueNotifier<String?>(null);

  static bool get android =>
      !kIsWeb && defaultTargetPlatform == TargetPlatform.android;

  static bool get ios => !kIsWeb && defaultTargetPlatform == TargetPlatform.iOS;

  static Future<bool> automaticIosSupported() async =>
      ios && (await _call<bool>('automaticIosSupported') ?? false);

  static Future<void> listen() async {
    if (!android) return;
    channel.setMethodCallHandler((call) async {
      if (call.method == 'openSite') {
        openedSite.value = call.arguments as String?;
      }
    });
    openedSite.value =
        await _call<String>('takeOpenedSite') ?? openedSite.value;
  }

  static Future<T?> _call<T>(String method, [Object? arguments]) async {
    try {
      return await channel.invokeMethod<T>(method, arguments);
    } on PlatformException {
      return null;
    } on MissingPluginException {
      return null;
    }
  }

  static Future<ArSupport> support() async {
    if (!android) return ArSupport.unsupported;
    return switch (await _call<String>('support')) {
      'supported' => ArSupport.supported,
      'unsupported' => ArSupport.unsupported,
      _ => ArSupport.unknown,
    };
  }

  static Future<bool> open(
    ArExperience e,
    String files, {
    required bool arabic,
    required bool viewer,
    bool test = false,
  }) async =>
      await _call<bool>(viewer ? 'openViewer' : 'openMonument', {
        'monument': jsonEncode(e.json),
        'files': files,
        'arabic': arabic,
        'test': test,
      }) ??
      false;

  static Future<bool> alertsEnabled() async =>
      android && (await _call<bool>('alertsEnabled') ?? false);

  static Future<ArAlertResult> enableAlerts(
    List<ArExperience> items,
  ) async {
    // Both languages: the alert speaks the one that is chosen when it appears.
    final sites = [
      for (final e in items.where((e) => e.hasAutomaticMap))
        {
          'id': e.id,
          'latitude': e.position.latitude,
          'longitude': e.position.longitude,
          'radius': e.alertRadius,
          'title': {
            'en': 'See ${e.name(false)} as it was',
            'ar': 'اكتشف ماضي ${e.name(true)}',
          },
          'body': const {
            'en':
                'An AR historical reconstruction is available where you are. Open TouRathi to see how this monument once looked.',
            'ar':
                'تتوفر إعادة بناء تاريخية بالواقع المعزز حيث أنت الآن. افتح تراثي لترى كيف كان هذا المعلم يبدو.',
          },
        },
    ];
    return switch (await _call<String>('enableAlerts', {
      'sites': jsonEncode(sites),
    })) {
      'on' => ArAlertResult.on,
      'denied' => ArAlertResult.denied,
      _ => ArAlertResult.failed,
    };
  }

  static Future<void> disableAlerts() async {
    await _call<bool>('disableAlerts');
  }
}
