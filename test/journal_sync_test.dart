import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:provider/provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'package:tourathi/core/providers/app_provider.dart';
import 'package:tourathi/data/mock/jordan_place_seed.dart';
import 'package:tourathi/features/journal/journal_entry.dart';
import 'package:tourathi/features/journal/journal_repository.dart';
import 'package:tourathi/features/journal/travel_journal_screen.dart';

/// Requests go to this in-memory server, never to the real project.
bool online = true;
final uploaded = <String, Map<String, dynamic>>{};

Future<http.Response> _server(http.Request request) async {
  if (!online) throw http.ClientException('offline');
  final headers = {'content-type': 'application/json'};
  if (request.url.path.endsWith('/travel_journal_entries')) {
    if (request.method == 'POST') {
      final body = jsonDecode(request.body);
      for (final row in body is List ? body : [body]) {
        uploaded[row['id'] as String] = Map<String, dynamic>.from(row as Map);
      }
      return http.Response('', 201, headers: headers, request: request);
    }
    return http.Response.bytes(
      utf8.encode(jsonEncode(uploaded.values.toList())),
      200,
      headers: headers,
      request: request,
    );
  }
  return http.Response('[]', 200, headers: headers, request: request);
}

String _part(Map<String, dynamic> json) =>
    base64Url.encode(utf8.encode(jsonEncode(json))).replaceAll('=', '');

Future<void> _signIn() async {
  final expires =
      DateTime.now().add(const Duration(hours: 2)).millisecondsSinceEpoch ~/
      1000;
  final token =
      '${_part({'alg': 'HS256', 'typ': 'JWT'})}.${_part({'sub': 'test-user', 'exp': expires})}.c2ln';
  await Supabase.instance.client.auth.setInitialSession(
    jsonEncode({
      'access_token': token,
      'refresh_token': 'test',
      'token_type': 'bearer',
      'expires_in': 7200,
      'expires_at': expires,
      'user': {
        'id': 'test-user',
        'aud': 'authenticated',
        'app_metadata': <String, dynamic>{},
        'user_metadata': <String, dynamic>{},
        'created_at': '2026-01-01T00:00:00Z',
      },
    }),
  );
}

JournalEntry _entry(String id, {String? tripId, String? tripName}) {
  final now = DateTime.utc(2026, 12, 20);
  return JournalEntry(
    id: id,
    userId: 'test-user',
    title: 'Sunset',
    body: 'Dead Sea',
    visibility: 'shared',
    createdAt: now,
    updatedAt: now,
    tripId: tripId,
    tripName: tripName,
  );
}

void main() {
  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
    await JordanPlaceSeed.loadBundledPlaces();
    await Supabase.initialize(
      url: 'https://example.invalid',
      publishableKey: 'sb_publishable_test',
      httpClient: MockClient(_server),
      authOptions: const FlutterAuthClientOptions(
        localStorage: EmptyLocalStorage(),
        detectSessionInUri: false,
        autoRefreshToken: false,
      ),
    );
  });
  setUp(() async {
    SharedPreferences.setMockInitialValues({});
    uploaded.clear();
    online = true;
    await _signIn();
  });

  test('Entries saved offline are uploaded once back online', () async {
    final repository = JournalRepository.instance;
    online = false;
    expect(await repository.save(_entry('j1')), isFalse);
    expect((await repository.loadMine()).single.pendingSync, isTrue);
    expect(await repository.syncPending(), isFalse);

    online = true;
    expect(await repository.syncPending(), isTrue);
    expect(uploaded.keys, ['j1']);
    expect((await repository.loadMine()).single.pendingSync, isFalse);
    expect(await repository.syncPending(), isFalse);
    // Supabase retries failed reads for several seconds while offline.
  }, timeout: const Timeout(Duration(minutes: 2)));

  testWidgets('An entry whose saved trip was deleted can still be edited', (
    tester,
  ) async {
    tester.view.physicalSize = const Size(412, 1400);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.runAsync(
      () => JournalRepository.instance.save(
        _entry('j2', tripId: 'deleted-plan', tripName: 'Petra weekend'),
      ),
    );
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const MaterialApp(home: TravelJournalScreen()),
      ),
    );
    Future<void> settle() async {
      for (var i = 0; i < 8; i++) {
        await tester.runAsync(
          () => Future<void>.delayed(const Duration(milliseconds: 20)),
        );
        await tester.pump(const Duration(milliseconds: 100));
      }
    }

    await settle();
    await tester.tap(find.byType(PopupMenuButton<String>).first);
    await settle();
    await tester.tap(find.text('Edit').last);
    await settle();
    expect(tester.takeException(), isNull);
    expect(find.text('Edit memory'), findsOneWidget);

    await tester.enterText(find.byType(TextField).first, '');
    await tester.tap(find.text('Save entry'));
    await settle();
    expect(find.text('Add a title first.'), findsOneWidget);

    await tester.enterText(find.byType(TextField).first, 'Sunset again');
    await tester.tap(find.text('Save entry'));
    await settle();
    await settle();
    expect(uploaded['j2']!['title'], 'Sunset again');
    expect(uploaded['j2']!['trip_name'], 'Petra weekend');
  });
}
