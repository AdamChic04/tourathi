import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/features/portals/creative_workshop_directory.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('Abdali workshop entries have distinct specific map pins', () async {
    final entries =
        jsonDecode(
              await rootBundle.loadString(
                'assets/data/creative_workshops_abdali.json',
              ),
            )
            as List<dynamic>;
    expect(entries, isNotEmpty);
    expect(entries.map((e) => e['id']).toSet().length, entries.length);
    expect(entries.map((e) => e['maps_url']).toSet().length, entries.length);
    for (final entry in entries) {
      final url = Uri.parse(entry['maps_url'] as String);
      expect(url.host, 'www.google.com');
      expect(url.path, startsWith('/maps/place/'));
      expect(
        url.toString(),
        contains('!3d${entry['latitude']}!4d${entry['longitude']}'),
      );
    }
  });

  testWidgets('Workshop directory shows venues and map actions', (
    tester,
  ) async {
    await tester.pumpWidget(
      MaterialApp(
        home: CreativeWorkshopDirectory(
          arabic: false,
          venueLoader:
              () async => [
                {
                  'name': 'Afanin Art Studio',
                  'address': 'Ibn Asaker St.',
                  'description': 'Art',
                },
                {
                  'name': 'Art Brush',
                  'address': 'Emad Centre',
                  'description': 'Art',
                },
              ],
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.text('Afanin Art Studio'), findsOneWidget);
    expect(find.text('Art Brush'), findsOneWidget);
    expect(find.text('Google Maps'), findsNWidgets(2));
  });

  testWidgets('Retry reloads the workshop directory after a failure', (
    tester,
  ) async {
    await tester.pumpWidget(
      MaterialApp(
        home: CreativeWorkshopDirectory(
          arabic: false,
          venueLoader: () async => throw StateError('offline'),
        ),
      ),
    );
    await tester.pumpAndSettle();
    rootBundle.clear();
    await tester.tap(find.text('Retry'));
    await tester.pump();
    expect(tester.takeException(), isNull);
    expect(find.text('Retry'), findsNothing);
    for (var i = 0; i < 20 && find.byType(ListView).evaluate().isEmpty; i++) {
      await tester.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 20)),
      );
      await tester.pump();
    }
    expect(find.text('Google Maps'), findsWidgets);
  });
}
