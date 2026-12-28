import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../core/auth/sign_in_gate.dart';
import '../ai_planner/saved_plans_store.dart';
import 'offline_trip.dart';

class PackTicket {
  const PackTicket(this.id, this.title, this.startsAt, this.status, this.note);
  final String id, title, status, note;
  final DateTime? startsAt;

  Map<String, dynamic> toJson() => {
    'id': id,
    'title': title,
    'at': startsAt?.toIso8601String(),
    'status': status,
    'note': note,
  };
  factory PackTicket.fromJson(Map<String, dynamic> j) => PackTicket(
    j['id'] as String,
    j['title'] as String,
    DateTime.tryParse(j['at'] as String? ?? ''),
    j['status'] as String,
    j['note'] as String,
  );
}

/// A hotel, camp or driver, typed in by the traveler.
class PackContact {
  const PackContact(this.name, this.phone, this.note);
  final String name, phone, note;
  Map<String, dynamic> toJson() => {'name': name, 'phone': phone, 'note': note};
  factory PackContact.fromJson(Map<String, dynamic> j) => PackContact(
    j['name'] as String,
    j['phone'] as String,
    j['note'] as String,
  );
}

/// Everything a traveler needs where there is no signal. It stays on this phone
/// and is never uploaded.
class OfflinePack {
  const OfflinePack({
    this.savedOn,
    this.tickets = const [],
    this.contacts = const [],
    this.passImage,
  });
  final DateTime? savedOn;
  final List<PackTicket> tickets;
  final List<PackContact> contacts;

  /// The Jordan Pass QR code, as a picture chosen by the traveler.
  final String? passImage;

  OfflinePack copyWith({
    DateTime? savedOn,
    List<PackTicket>? tickets,
    List<PackContact>? contacts,
    String? Function()? passImage,
  }) => OfflinePack(
    savedOn: savedOn ?? this.savedOn,
    tickets: tickets ?? this.tickets,
    contacts: contacts ?? this.contacts,
    passImage: passImage == null ? this.passImage : passImage(),
  );
}

class OfflinePackResult {
  const OfflinePackResult(
    this.pack,
    this.trips,
    this.tripsFailed,
    this.ticketsSaved,
  );
  final OfflinePack pack;
  final int trips, tripsFailed;

  /// Null without an account, false when they could not be fetched.
  final bool? ticketsSaved;
}

class OfflinePackStore {
  OfflinePackStore._();
  static String get _key =>
      'tourathi.offline_pack.v1.${SignInGate.userId ?? 'guest'}';

  static Future<OfflinePack> load() async {
    try {
      final raw = (await SharedPreferences.getInstance()).getString(_key);
      if (raw == null) return const OfflinePack();
      final j = jsonDecode(raw) as Map<String, dynamic>;
      return OfflinePack(
        savedOn: DateTime.tryParse(j['saved'] as String? ?? ''),
        tickets: [
          for (final t in j['tickets'] as List)
            PackTicket.fromJson(t as Map<String, dynamic>),
        ],
        contacts: [
          for (final c in j['contacts'] as List)
            PackContact.fromJson(c as Map<String, dynamic>),
        ],
        passImage: j['pass'] as String?,
      );
    } catch (_) {
      return const OfflinePack();
    }
  }

  static Future<void> store(OfflinePack pack) async {
    final ok = await (await SharedPreferences.getInstance()).setString(
      _key,
      jsonEncode({
        'saved': pack.savedOn?.toIso8601String(),
        'tickets': [for (final t in pack.tickets) t.toJson()],
        'contacts': [for (final c in pack.contacts) c.toJson()],
        'pass': pack.passImage,
      }),
    );
    if (!ok) throw StateError('Could not store the pack');
  }

  /// The one tap: tickets and the roads of every saved plan.
  static Future<OfflinePackResult> saveAll({
    OfflineTripStore trips = const OfflineTripStore(),
  }) async {
    var pack = await load();
    bool? ticketsSaved;
    if (SignInGate.signedIn) {
      try {
        pack = pack.copyWith(tickets: await _tickets());
        ticketsSaved = true;
      } catch (_) {
        ticketsSaved = false; // Earlier saved tickets are kept.
      }
    }
    var saved = 0, failed = 0;
    for (final plan in await SavedPlansStore.instance.load()) {
      try {
        await trips.save(plan);
        saved++;
      } catch (_) {
        failed++;
      }
    }
    if (ticketsSaved != false && failed == 0) {
      pack = pack.copyWith(savedOn: DateTime.now());
    }
    await store(pack);
    return OfflinePackResult(pack, saved, failed, ticketsSaved);
  }

  static Future<List<PackTicket>> _tickets() async {
    final db = Supabase.instance.client;
    final me = SignInGate.userId!;
    final trips = await db
        .from('organizer_bookings')
        .select()
        .eq('tourist_id', me)
        .inFilter('status', ['pending', 'confirmed']);
    final ids = [for (final b in trips) b['event_id'] as String];
    final events = {
      if (ids.isNotEmpty)
        for (final e in await db
            .from('organizer_events')
            .select()
            .inFilter('id', ids))
          e['id'] as String: e,
    };
    final meals = await db
        .from('food_meal_bookings')
        .select()
        .eq('guest_id', me)
        .inFilter('status', ['pending', 'confirmed']);
    DateTime? time(Object? v) => DateTime.tryParse('$v')?.toLocal();
    return [
      for (final b in trips)
        if (events[b['event_id']] case final e?)
          PackTicket(
            b['id'] as String,
            '${e['title']}',
            time(e['starts_at']),
            '${b['status']}',
            '${e['destination'] ?? ''}',
          ),
      for (final b in meals)
        PackTicket(
          b['id'] as String,
          '${b['meal_title']}',
          time(b['starts_at']),
          '${b['status']}',
          '${b['meeting_instructions'] ?? ''}',
        ),
    ]..sort(
      (a, b) => (a.startsAt ?? DateTime(3000)).compareTo(
        b.startsAt ?? DateTime(3000),
      ),
    );
  }
}
