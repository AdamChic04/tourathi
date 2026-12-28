import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

/// Saved places and trip plans made before signing in belong to the person who
/// then signs in on this phone. They are moved, never copied, so that a second
/// account on the same phone does not receive them too.
class GuestData {
  GuestData._();
  static const favorites = 'tourathi.favorites.v1.';
  static const plans = 'tourathi.saved_ai_plans.v2.';

  static Future<void> moveTo(String userId) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final liked = prefs.getStringList('${favorites}local-guest');
      if (liked != null) {
        final key = '$favorites$userId';
        final all = {...?prefs.getStringList(key), ...liked}.toList();
        if (await prefs.setStringList(key, all)) {
          await prefs.remove('${favorites}local-guest');
        }
      }
      final made = prefs.getString('${plans}demo-guest');
      if (made != null) {
        final key = '$plans$userId';
        final mine = jsonDecode(prefs.getString(key) ?? '[]') as List;
        final ids = {for (final p in mine) (p as Map)['id']};
        final all = [
          for (final p in jsonDecode(made) as List)
            if (!ids.contains((p as Map)['id'])) p,
          ...mine,
        ];
        if (await prefs.setString(key, jsonEncode(all))) {
          await prefs.remove('${plans}demo-guest');
        }
      }
    } catch (_) {
      // Left where it is; signing in must not fail because of this.
    }
  }

  /// Removes everything this phone keeps for a deleted account.
  static Future<void> forget(String userId) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      for (final key in prefs.getKeys().toList()) {
        if (key.contains(userId)) await prefs.remove(key);
      }
    } catch (_) {
      // Nothing more can be done on this device.
    }
  }
}
