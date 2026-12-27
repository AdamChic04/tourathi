import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/core/services/share_text.dart';
import 'package:tourathi/core/theme/app_colors.dart';
import 'package:tourathi/core/theme/app_theme.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/data/models/models.dart';
import 'package:tourathi/data/models/place_contact.dart';
import 'package:tourathi/data/models/place_visit_facts.dart';
import 'package:tourathi/data/repositories/place_visit_facts_repository.dart';

double _contrast(Color a, Color b) {
  final x = a.computeLuminance(), y = b.computeLuminance();
  return ((x > y ? x : y) + .05) / ((x > y ? y : x) + .05);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUpAll(JordanPlaceSeed.loadBundledPlaces);
  Place place(String id) =>
      JordanPlaceSeed.places.firstWhere((place) => place.id == id);

  test('hours and prices are there without a connection', () {
    final pella = PlaceVisitFactsRepository.forId('irbid-pella')!;
    expect(pella.hoursTextEn, contains('08:00–17:00'));
    expect(pella.hoursSourceUrl, startsWith('https://jordanpass.jo'));
    expect(pella.admissionInternational, 2);
  });

  test('the facts checked last win, section by section', () {
    const online = PlaceVisitFacts(
      placeId: 'x',
      gpsLat: 30,
      gpsLon: 35,
      hoursTextEn: 'online',
      hoursCheckedOn: '2027-02-01',
    );
    final merged = online.updatedFrom(
      const PlaceVisitFacts(
        placeId: 'x',
        hoursTextEn: 'bundled',
        hoursCheckedOn: '2026-12-28',
        admissionKind: 'site_entry',
        admissionInternational: 3,
        admissionCheckedOn: '2026-12-28',
      ),
    );
    expect(merged.hoursTextEn, 'online');
    expect(merged.admissionInternational, 3);
    expect(merged.gpsLat, 30);
  });

  test('every published phone number is a valid Jordanian one', () {
    var count = 0;
    for (final place in JordanPlaceSeed.places) {
      final contact = PlaceContact.of(place);
      if (contact?.callUri case final call?) {
        count++;
        expect(call.path, matches(r'^\+962(7\d{8}|[2-6]\d{7})$'));
      }
    }
    expect(count, greaterThan(25));
  });

  test('WhatsApp is offered for mobiles, never for landlines', () {
    final yaHala = PlaceContact.of(place('listing-ya-hala-restaurant'))!;
    expect(yaHala.whatsAppConfirmed, isTrue);
    final link = yaHala.whatsAppUri('Hello & welcome')!;
    expect('$link', startsWith('https://wa.me/962798751743?text='));
    expect(link.queryParameters['text'], 'Hello & welcome');
    final landline = PlaceContact.of(place('madaba-mount-nebo'))!;
    expect(landline.whatsAppUri('Hello'), isNull);
  });

  test('shared places name the place and link to the map', () {
    final text = ShareText.place(place('maan-petra'), false);
    expect(text, startsWith('Petra'));
    expect(text, contains('https://'));
    expect(ShareText.place(place('maan-petra'), true), contains('الموقع'));
  });

  test('chip labels stay readable, selected or not', () {
    for (final dark in [true, false]) {
      final theme = dark ? AppTheme.darkTheme() : AppTheme.lightTheme();
      final color = theme.chipTheme.labelStyle!.color as WidgetStateColor;
      expect(
        _contrast(color.resolve({WidgetState.selected}), AppColors.desertGold),
        greaterThan(7),
      );
    }
  });

  test('no label in the app is smaller than 11', () {
    final small = RegExp(r'fontSize: (\d+(?:\.\d+)?)');
    for (final file in Directory('lib').listSync(recursive: true)) {
      if (file is! File || !file.path.endsWith('.dart')) continue;
      if (RegExp(r'_ar/|/ar/|splash|ai_picture_label').hasMatch(file.path)) {
        continue;
      }
      for (final m in small.allMatches(file.readAsStringSync())) {
        expect(
          double.parse(m[1]!),
          greaterThanOrEqualTo(11),
          reason: file.path,
        );
      }
    }
  });
}
