import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:tourathi/features/time_traveler/storytelling_card.dart';
import 'package:tourathi/features/time_traveler/recorded_narration.dart';

void main() {
  testWidgets('Narrated stories switch between English and Arabic', (
    tester,
  ) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: SingleChildScrollView(
            child: StorytellingCard(
              siteId: 'petra',
              title: 'Petra',
              story: 'Story',
              detail: 'Detail',
              sourceUrl: '',
              arabic: false,
            ),
          ),
        ),
      ),
    );
    await tester.tap(find.text('Open narrated story'));
    await tester.pumpAndSettle();
    expect(
      tester.widget<RecordedNarration>(find.byType(RecordedNarration)).arabic,
      isFalse,
    );
    await tester.tap(find.text('العربية'));
    await tester.pumpAndSettle();
    expect(
      tester.widget<RecordedNarration>(find.byType(RecordedNarration)).arabic,
      isTrue,
    );
    expect(find.text('Historical source'), findsNothing);
    expect(find.text('Curated offline story'), findsNothing);
  });
  testWidgets('Offline story opens with narration without source labels', (
    tester,
  ) async {
    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: SingleChildScrollView(
            child: StorytellingCard(
              siteId: 'test-site',
              title: 'Petra',
              story: 'A historical guide.',
              detail: 'Look at the carved columns.',
              sourceUrl: 'https://whc.unesco.org/en/list/326/',
              arabic: false,
            ),
          ),
        ),
      ),
    );
    await tester.tap(find.text('Open offline story'));
    await tester.pumpAndSettle();
    expect(find.text('Curated offline story'), findsNothing);
    expect(find.text('A historical guide.'), findsOneWidget);
    expect(find.text('Device voice narration'), findsOneWidget);
    expect(find.text('Historical source'), findsNothing);
  });
}
