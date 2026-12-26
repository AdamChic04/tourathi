import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:tourathi/features/time_traveler/story_service.dart';
import 'package:tourathi/features/time_traveler/storytelling_card.dart';

class _PendingStoryService extends StoryService {
  _PendingStoryService()
    : super(client: MockClient((_) async => http.Response('', 503)));

  final pending = Completer<GeneratedStory>();

  @override
  bool get configured => true;

  @override
  Future<GeneratedStory> generate(String siteId, bool arabic) => pending.future;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('a late AI response cannot replace another site story', (
    tester,
  ) async {
    final service = _PendingStoryService();
    final site = ValueNotifier('petra');
    addTearDown(site.dispose);
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ValueListenableBuilder<String>(
            valueListenable: site,
            builder:
                (_, id, _) => SingleChildScrollView(
                  child: StorytellingCard(
                    siteId: id,
                    title: 'Story $id',
                    story: 'Offline $id',
                    detail: 'Detail $id',
                    sourceUrl: 'https://example.com',
                    arabic: false,
                    service: service,
                  ),
                ),
          ),
        ),
      ),
    );
    await tester.tap(find.text('Open narrated story'));
    await tester.pump();
    await tester.ensureVisible(find.text('Generate AI story'));
    await tester.tap(find.text('Generate AI story'));
    await tester.pump();
    expect(find.text('Preparing your story…'), findsOneWidget);

    site.value = 'jerash';
    await tester.pump();
    service.pending.complete(const GeneratedStory('Old result', ['Old text']));
    await tester.pump();
    expect(find.text('Old result'), findsNothing);
    expect(find.text('Open narrated story'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
  });
}
