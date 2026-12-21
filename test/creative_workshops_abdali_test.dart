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
}
