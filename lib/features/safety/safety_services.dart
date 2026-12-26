import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:geolocator/geolocator.dart';
import 'package:latlong2/latlong.dart';

enum SafetyServiceType { emergencyHospital, hospital, emergencyClinic, police }

class SafetyService {
  const SafetyService({
    required this.id,
    required this.name,
    required this.nameAr,
    required this.type,
    required this.point,
    required this.source,
  });
  final String id, name, nameAr, source;
  final SafetyServiceType type;
  final LatLng point;

  factory SafetyService.fromJson(Map<String, dynamic> json) => SafetyService(
    id: json['id'] as String,
    name: json['name'] as String,
    nameAr: json['nameAr'] as String,
    type: switch (json['type']) {
      'emergency_hospital' => SafetyServiceType.emergencyHospital,
      'emergency_clinic' => SafetyServiceType.emergencyClinic,
      'police' => SafetyServiceType.police,
      _ => SafetyServiceType.hospital,
    },
    point: LatLng(
      (json['lat'] as num).toDouble(),
      (json['lon'] as num).toDouble(),
    ),
    source: json['source'] as String,
  );

  bool get isPolice => type == SafetyServiceType.police;
  double distanceKm(LatLng from) => const Distance()(from, point) / 1000;
}

class SafetyServices {
  SafetyServices._();
  static Future<List<SafetyService>>? _loading;
  static List<SafetyService>? _cache;
  static Future<List<SafetyService>> load() =>
      _cache != null
          ? Future.value(_cache!)
          : _loading ??= _read().whenComplete(() => _loading = null);
  static Future<List<SafetyService>> _read() async {
    final data =
        jsonDecode(
              await rootBundle.loadString(
                'assets/data/jordan_safety_services.json',
                cache: false,
              ),
            )
            as List;
    return _cache = data
        .cast<Map<String, dynamic>>()
        .map(SafetyService.fromJson)
        .toList(growable: false);
  }

  static List<SafetyService> nearest(
    List<SafetyService> services,
    LatLng from, {
    bool? police,
  }) {
    final filtered =
        services.where((s) => police == null || s.isPolice == police).toList();
    filtered.sort((a, b) => a.distanceKm(from).compareTo(b.distanceKm(from)));
    final unique = <SafetyService>[];
    for (final service in filtered) {
      final name = service.name.toLowerCase().replaceAll(RegExp(r'\s+'), '');
      if (unique.any(
        (s) =>
            s.name.toLowerCase().replaceAll(RegExp(r'\s+'), '') == name &&
            s.distanceKm(service.point) < .15,
      ))
        continue;
      unique.add(service);
    }
    return unique;
  }

  static Future<LatLng> currentLocation() async {
    if (!await Geolocator.isLocationServiceEnabled())
      throw const LocationFailure(false);
    var permission = await Geolocator.checkPermission();
    if (permission == LocationPermission.denied)
      permission = await Geolocator.requestPermission();
    if (permission == LocationPermission.deniedForever)
      throw const LocationFailure(true);
    if (permission == LocationPermission.denied)
      throw const LocationFailure(false);
    final position = await Geolocator.getCurrentPosition(
      locationSettings: const LocationSettings(
        accuracy: LocationAccuracy.high,
        timeLimit: Duration(seconds: 20),
      ),
    );
    return LatLng(position.latitude, position.longitude);
  }
}

class LocationFailure implements Exception {
  const LocationFailure(this.needsSettings);
  final bool needsSettings;
}
