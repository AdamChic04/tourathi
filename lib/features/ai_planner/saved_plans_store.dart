import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/auth/demo_session.dart';

import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';

class SavedPlanDay {
  const SavedPlanDay({required this.region, required this.placeIds});

  final String region;
  final List<String> placeIds;

  Map<String, Object?> toJson() => {'region': region, 'placeIds': placeIds};

  factory SavedPlanDay.fromJson(Map<String, dynamic> json) => SavedPlanDay(
    region: json['region'] as String? ?? 'Jordan',
    placeIds: (json['placeIds'] as List<dynamic>? ?? const [])
        .whereType<String>()
        .toList(growable: false),
  );
}

class SavedPlanRecord {
  const SavedPlanRecord({
    required this.id,
    required this.createdAt,
    required this.destination,
    required this.budget,
    required this.travelers,
    required this.daysCount,
    required this.interests,
    required this.pace,
    required this.discovery,
    required this.visitorClass,
    required this.estimatedLow,
    required this.estimatedHigh,
    required this.usedAi,
    required this.days,
    required this.priceSnapshots,
    this.title = '',
    this.titleAr = '',
    this.travelDate = '',
    this.startLocation = 'Amman',
    this.mobilityNeeds = '',
    this.accessibilityNeeds = '',
    this.dietaryNeeds = '',
    this.explanation = '',
    this.placeReasons = const {},
    this.chatHistory = const [],
    this.otherCostsAllowance = 0,
    this.additionalRequests = '',
    this.mustVisitId = '',
  });

  final String id;
  final DateTime createdAt;
  final String destination;
  final String title;
  final String titleAr;

  String displayTitle(bool isArabic) =>
      isArabic && titleAr.isNotEmpty
          ? titleAr
          : title.isNotEmpty
          ? title
          : destination;
  final double budget;
  final int travelers;
  final int daysCount;
  final List<String> interests;
  final String pace;
  final String discovery;
  final String visitorClass;
  final double estimatedLow;
  final double estimatedHigh;
  final bool usedAi;
  final List<SavedPlanDay> days;
  final Map<String, Map<String, Object?>> priceSnapshots;
  final String travelDate;
  final String startLocation;
  final String mobilityNeeds;
  final String accessibilityNeeds;
  final String dietaryNeeds;
  final String explanation;
  final Map<String, String> placeReasons;
  final List<String> chatHistory;
  final double otherCostsAllowance;
  final String additionalRequests;

  /// The place this trip was started from, if any.
  final String mustVisitId;

  Map<String, Object?> toJson() => {
    'id': id,
    'createdAt': createdAt.toIso8601String(),
    'destination': destination,
    'title': title,
    'titleAr': titleAr,
    'budget': budget,
    'travelers': travelers,
    'daysCount': daysCount,
    'interests': interests,
    'pace': pace,
    'discovery': discovery,
    'visitorClass': visitorClass,
    'estimatedLow': estimatedLow,
    'estimatedHigh': estimatedHigh,
    'usedAi': usedAi,
    'days': days.map((day) => day.toJson()).toList(),
    'priceSnapshots': priceSnapshots,
    'travelDate': travelDate,
    'startLocation': startLocation,
    'mobilityNeeds': mobilityNeeds,
    'accessibilityNeeds': accessibilityNeeds,
    'dietaryNeeds': dietaryNeeds,
    'explanation': explanation,
    'placeReasons': placeReasons,
    'chatHistory': chatHistory,
    'otherCostsAllowance': otherCostsAllowance,
    'additionalRequests': additionalRequests,
    'mustVisitId': mustVisitId,
  };

  factory SavedPlanRecord.fromJson(
    Map<String, dynamic> json,
  ) => SavedPlanRecord(
    id: json['id'] as String? ?? '',
    createdAt:
        DateTime.tryParse(json['createdAt'] as String? ?? '') ??
        DateTime.fromMillisecondsSinceEpoch(0),
    destination: json['destination'] as String? ?? 'Jordan',
    title: json['title'] as String? ?? '',
    titleAr: json['titleAr'] as String? ?? '',
    budget: (json['budget'] as num?)?.toDouble() ?? 0,
    travelers: (json['travelers'] as num?)?.toInt() ?? 1,
    daysCount: (json['daysCount'] as num?)?.toInt() ?? 1,
    interests: (json['interests'] as List<dynamic>? ?? const [])
        .whereType<String>()
        .toList(growable: false),
    pace: json['pace'] as String? ?? 'balanced',
    discovery: json['discovery'] as String? ?? 'mixed',
    visitorClass: json['visitorClass'] as String? ?? 'international',
    estimatedLow: (json['estimatedLow'] as num?)?.toDouble() ?? 0,
    estimatedHigh: (json['estimatedHigh'] as num?)?.toDouble() ?? 0,
    usedAi: json['usedAi'] as bool? ?? false,
    days: (json['days'] as List<dynamic>? ?? const [])
        .whereType<Map<String, dynamic>>()
        .map(SavedPlanDay.fromJson)
        .toList(growable: false),
    priceSnapshots: (json['priceSnapshots'] as Map<String, dynamic>? ?? {}).map(
      (key, value) => MapEntry(
        key,
        value is Map<String, dynamic>
            ? Map<String, Object?>.from(value)
            : <String, Object?>{},
      ),
    ),
    travelDate: json['travelDate'] as String? ?? '',
    startLocation: json['startLocation'] as String? ?? 'Amman',
    mobilityNeeds: json['mobilityNeeds'] as String? ?? '',
    accessibilityNeeds: json['accessibilityNeeds'] as String? ?? '',
    dietaryNeeds: json['dietaryNeeds'] as String? ?? '',
    explanation: json['explanation'] as String? ?? '',
    placeReasons: (json['placeReasons'] as Map<String, dynamic>? ?? {}).map(
      (key, value) => MapEntry(key, value is String ? value : ''),
    ),
    chatHistory: (json['chatHistory'] as List<dynamic>? ?? const [])
        .whereType<String>()
        .toList(growable: false),
    otherCostsAllowance: (json['otherCostsAllowance'] as num?)?.toDouble() ?? 0,
    additionalRequests: json['additionalRequests'] as String? ?? '',
    mustVisitId: json['mustVisitId'] as String? ?? '',
  );
}

class SavedPlansStore {
  SavedPlansStore._();
  static final instance = SavedPlansStore._();

  String get _storageKey {
    String? userId;
    try {
      userId = Supabase.instance.client.auth.currentUser?.id;
    } catch (_) {}
    final owner = userId ?? 'demo-${DemoSession.role ?? 'guest'}';
    return 'tourathi.saved_ai_plans.v2.$owner';
  }

  Future<void> _pendingWrites = Future<void>.value();

  Future<void> _writeSerially(Future<void> Function() action) {
    final next = _pendingWrites.then((_) => action());
    // A failed write must not prevent later saves or deletes.
    _pendingWrites = next.catchError((Object _) {});
    return next;
  }

  Future<List<SavedPlanRecord>> load() async {
    final key = _storageKey;
    await _pendingWrites;
    return _load(key);
  }

  Future<List<SavedPlanRecord>> _load(String key) async {
    final prefs = await SharedPreferences.getInstance();
    var raw = prefs.getString(key);
    // Older releases stored plans without an account identifier. Recover them
    // only in the local guest session so they cannot leak into another account.
    if (raw == null && key == 'tourathi.saved_ai_plans.v2.demo-guest') {
      const legacyKey = 'tourathi.saved_ai_plans.v1';
      final legacy = prefs.getString(legacyKey);
      if (legacy != null && legacy.isNotEmpty) {
        raw = legacy;
        if (await prefs.setString(key, legacy)) {
          await prefs.remove(legacyKey);
        }
      }
    }
    if (raw == null || raw.isEmpty) return const [];
    final decoded = jsonDecode(raw);
    if (decoded is! List) return const [];
    final records = decoded
        .whereType<Map<String, dynamic>>()
        .map(SavedPlanRecord.fromJson)
        .toList(growable: false);
    return _withTitles(records);
  }

  // Assign legacy plans titles in a stable order and keep already saved names.
  List<SavedPlanRecord> _withTitles(List<SavedPlanRecord> records) {
    final used = <String>{};
    final titles = <String, SavedPlanRecord>{};
    for (final record in records.where((r) => r.title.isNotEmpty)) {
      titles[record.id] = record;
      used.add(record.title.toLowerCase());
      if (record.titleAr.isNotEmpty) used.add(record.titleAr.toLowerCase());
    }
    final unnamed =
        records.where((r) => r.title.isEmpty).toList()..sort((a, b) {
          final date = a.createdAt.compareTo(b.createdAt);
          return date != 0 ? date : a.id.compareTo(b.id);
        });
    final places = <String, Place>{
      for (final place in JordanPlaceSeed.places) place.id: place,
    };
    for (final record in unnamed) {
      final named = <Place>[];
      final seen = <String>{};
      for (final day in record.days) {
        for (final id in day.placeIds) {
          final place = places[id];
          if (place != null && seen.add(id)) named.add(place);
          if (named.length == 2) break;
        }
        if (named.length == 2) break;
      }
      final en =
          named.isEmpty
              ? '${record.destination} trip'
              : named.map((p) => p.name).join(' & ');
      final ar =
          named.isEmpty
              ? 'رحلة ${record.destination}'
              : named.map((p) => p.nameAr).join(' و');
      var title = en;
      var titleAr = ar;
      var number = 2;
      while (used.contains(title.toLowerCase()) ||
          used.contains(titleAr.toLowerCase())) {
        title = '$en · $number';
        titleAr = '$ar · $number';
        number++;
      }
      used.add(title.toLowerCase());
      used.add(titleAr.toLowerCase());
      titles[record.id] = SavedPlanRecord.fromJson({
        ...record.toJson(),
        'title': title,
        'titleAr': titleAr,
      });
    }
    return records.map((r) => titles[r.id] ?? r).toList(growable: false);
  }

  Future<void> save(SavedPlanRecord record) {
    final key = _storageKey;
    return _writeSerially(() async {
      final records = [...await _load(key)];
      final existing =
          records.where((item) => item.id == record.id).firstOrNull;
      if (existing != null) {
        record = SavedPlanRecord.fromJson({
          ...record.toJson(),
          'title': existing.title,
          'titleAr': existing.titleAr,
        });
      }
      records.removeWhere((existing) => existing.id == record.id);
      records.insert(0, record);
      final prefs = await SharedPreferences.getInstance();
      final ok = await prefs.setString(
        key,
        jsonEncode(_withTitles(records).map((item) => item.toJson()).toList()),
      );
      if (!ok) {
        throw StateError('The itinerary could not be stored on this device.');
      }
    });
  }

  Future<void> delete(String id) {
    final key = _storageKey;
    return _writeSerially(() async {
      final records = [...await _load(key)]
        ..removeWhere((record) => record.id == id);
      final prefs = await SharedPreferences.getInstance();
      final ok = await prefs.setString(
        key,
        jsonEncode(records.map((item) => item.toJson()).toList()),
      );
      if (!ok) throw StateError('The saved itinerary could not be deleted.');
    });
  }
}
