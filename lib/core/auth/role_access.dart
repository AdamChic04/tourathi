import 'dart:async';

import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

/// The account's role, and whether the server confirmed it just now.
class RoleAnswer {
  const RoleAnswer(this.role, {this.offline = false});
  final String role;
  final bool offline;
}

/// Asks the server for the role. Without a connection, a visitor account that
/// was confirmed earlier on this phone still opens. Organizer, seller and
/// administrator work always needs the server, so those are never opened from
/// memory. The server checks every action by itself in all cases.
class RoleAccess {
  RoleAccess._();

  static const roles = {'tourist', 'organizer', 'seller', 'admin'};
  static String _key(String userId) => 'tourathi.confirmed_role.v1.$userId';

  static Future<RoleAnswer> resolve({
    required String userId,
    required Future<String> Function() fetch,
    Duration limit = const Duration(seconds: 8),
  }) async {
    try {
      final role = await fetch().timeout(limit);
      if (!roles.contains(role)) throw StateError('Unknown role');
      await _remember(userId, role);
      return RoleAnswer(role);
    } catch (error) {
      if (!isConnectionProblem(error)) {
        await forget(userId);
        rethrow;
      }
      final known = await _recall(userId);
      if (known == 'tourist') return const RoleAnswer('tourist', offline: true);
      rethrow;
    }
  }

  /// Only known transport failures may use a previously confirmed visitor
  /// role. Server refusals and unexpected programming errors must fail closed.
  static bool isConnectionProblem(Object error) =>
      error is TimeoutException ||
      error is http.ClientException ||
      error is AuthRetryableFetchException;

  static Future<void> forget(String userId) async {
    try {
      await (await SharedPreferences.getInstance()).remove(_key(userId));
    } catch (_) {
      // Only a shortcut for offline use.
    }
  }

  static Future<void> _remember(String userId, String role) async {
    try {
      await (await SharedPreferences.getInstance()).setString(
        _key(userId),
        role,
      );
    } catch (_) {
      // Only a shortcut for offline use.
    }
  }

  static Future<String?> _recall(String userId) async {
    try {
      return (await SharedPreferences.getInstance()).getString(_key(userId));
    } catch (_) {
      return null;
    }
  }
}
