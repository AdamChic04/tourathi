import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/demo_session.dart';
import '../models/models.dart';

enum PlaceFeedbackSaveStatus { sent, savedOnDevice }

/// Stores visitor corrections locally when offline and syncs them after login.
class PlaceFeedbackRepository {
  PlaceFeedbackRepository._();
  static final instance = PlaceFeedbackRepository._();

  String? get _userId {
    try {
      return Supabase.instance.client.auth.currentUser?.id;
    } catch (_) {
      return null;
    }
  }

  String get _queueKey {
    final owner = _userId ?? 'local-${DemoSession.role ?? 'guest'}';
    return 'tourathi.place_feedback.v1.${owner.replaceAll(':', '_')}';
  }

  Future<PlaceFeedbackSaveStatus> submit({
    required Place place,
    required String issue,
    required String details,
  }) async {
    final row = <String, dynamic>{
      'place_id': place.id,
      'place_name': place.name,
      'governorate': place.location,
      'issue_type': issue,
      'details': details.trim(),
      'created_at': DateTime.now().toUtc().toIso8601String(),
    };
    final userId = _userId;
    if (userId != null) {
      try {
        await Supabase.instance.client.from('place_feedback').insert({
          ...row,
          'user_id': userId,
        });
        return PlaceFeedbackSaveStatus.sent;
      } catch (_) {
        // Keep the report for retry rather than discarding it on a bad network.
      }
    }
    await _enqueue(row);
    return PlaceFeedbackSaveStatus.savedOnDevice;
  }

  Future<void> syncPending() async {
    final userId = _userId;
    if (userId == null) return;
    final prefs = await SharedPreferences.getInstance();
    final key = _queueKey;
    final raw = prefs.getString(key);
    if (raw == null || raw.isEmpty) return;
    final pending =
        (jsonDecode(raw) as List).whereType<Map<String, dynamic>>().toList();
    final remaining = <Map<String, dynamic>>[];
    for (final row in pending) {
      try {
        await Supabase.instance.client.from('place_feedback').insert({
          ...row,
          'user_id': userId,
        });
      } catch (_) {
        remaining.add(row);
      }
    }
    await prefs.setString(key, jsonEncode(remaining));
  }

  Future<void> _enqueue(Map<String, dynamic> row) async {
    final prefs = await SharedPreferences.getInstance();
    final items = <Map<String, dynamic>>[];
    final raw = prefs.getString(_queueKey);
    if (raw != null && raw.isNotEmpty) {
      try {
        items.addAll(
          (jsonDecode(raw) as List).whereType<Map<String, dynamic>>(),
        );
      } catch (_) {
        // Replace malformed local queue with the valid report being submitted.
      }
    }
    items.add(row);
    final saved = await prefs.setString(_queueKey, jsonEncode(items));
    if (!saved) throw StateError('Could not save the correction report.');
  }
}
