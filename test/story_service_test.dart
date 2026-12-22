import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:tourathi/features/time_traveler/story_service.dart';

void main() {
  test('Requests a catalog story in the selected language', () async {
    final service = StoryService(
      plannerUrl: 'https://example.com/api/plan',
      client: MockClient((request) async {
        expect(request.url.toString(), 'https://example.com/api/story');
        expect(jsonDecode(request.body), {'siteId': 'petra', 'language': 'ar'});
        return http.Response.bytes(
          utf8.encode(
            jsonEncode({
              'title': 'البتراء',
              'paragraphs': ['قصة البتراء'],
            }),
          ),
          200,
        );
      }),
    );
    final story = await service.generate('petra', true);
    expect(story.title, 'البتراء');
    expect(story.narration, 'قصة البتراء');
    service.close();
  });

  test('Rejects invalid responses and unconfigured services', () async {
    final service = StoryService(
      plannerUrl: 'https://example.com/api/plan',
      client: MockClient(
        (_) async => http.Response('{"title":"x","paragraphs":[5]}', 200),
      ),
    );
    await expectLater(service.generate('petra', false), throwsFormatException);
    service.close();
    final offline = StoryService(plannerUrl: '');
    expect(offline.configured, isFalse);
    await expectLater(offline.generate('petra', false), throwsStateError);
    offline.close();
  });
}
