import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'package:tourathi/features/journal/journal_entry.dart';
import 'package:tourathi/features/journal/journal_repository.dart';

/// Requests go to this in-memory server, never to the real project.
final rows = <String, Map<String, dynamic>>{};
final photos = <String>{};
bool copyWorks = true, removeWorks = true, deleteWorks = true;

Future<http.Response> _server(http.Request request) async {
  http.Response reply(Object? body, [int status = 200]) => http.Response(
    jsonEncode(body),
    status,
    headers: {'content-type': 'application/json'},
    request: request,
  );
  final path = request.url.path;
  if (path.endsWith('/travel_journal_entries')) {
    if (request.method == 'POST') {
      final body = jsonDecode(request.body);
      for (final row in body is List ? body : [body]) {
        rows[row['id'] as String] = Map<String, dynamic>.from(row as Map);
      }
      return reply(null, 201);
    }
    if (request.method == 'DELETE') {
      if (!deleteWorks) return reply({'message': 'denied'}, 403);
      rows.remove(request.url.queryParameters['id']!.substring(3));
      return reply(null, 204);
    }
    return reply(rows.values.toList());
  }
  if (path.endsWith('/object/copy')) {
    final body = jsonDecode(request.body) as Map;
    if (!copyWorks || !photos.contains(body['sourceKey'])) {
      return reply({'message': 'no', 'statusCode': '500'}, 500);
    }
    photos.add(body['destinationKey'] as String);
    return reply({'Key': body['destinationKey']});
  }
  if (path.endsWith('/object/journal-media') && request.method == 'DELETE') {
    if (!removeWorks) return reply({'message': 'no', 'statusCode': '500'}, 500);
    for (final name in (jsonDecode(request.body) as Map)['prefixes'] as List) {
      photos.remove(name);
    }
    return reply([]);
  }
  if (path.contains('/object/journal-media/') && request.method == 'POST') {
    photos.add(path.split('/object/journal-media/').last);
    return reply({'Key': 'journal-media/x', 'Id': 'x'});
  }
  return reply([]);
}

String _part(Map<String, dynamic> json) =>
    base64Url.encode(utf8.encode(jsonEncode(json))).replaceAll('=', '');

Future<void> _signIn() async {
  final expires =
      DateTime.now().add(const Duration(hours: 2)).millisecondsSinceEpoch ~/
      1000;
  await Supabase.instance.client.auth.setInitialSession(
    jsonEncode({
      'access_token':
          '${_part({'alg': 'HS256', 'typ': 'JWT'})}.${_part({'sub': 'me', 'exp': expires})}.c2ln',
      'refresh_token': 'test',
      'token_type': 'bearer',
      'expires_in': 7200,
      'expires_at': expires,
      'user': {
        'id': 'me',
        'aud': 'authenticated',
        'app_metadata': <String, dynamic>{},
        'user_metadata': <String, dynamic>{},
        'created_at': '2026-01-01T00:00:00Z',
      },
    }),
  );
}

JournalEntry _entry(String visibility, String? photo) => JournalEntry(
  id: 'j1',
  userId: 'me',
  title: 'Sunset',
  body: '',
  visibility: visibility,
  createdAt: DateTime.utc(2026, 12, 20),
  updatedAt: DateTime.utc(2026, 12, 20),
  photoPath: photo,
);

void main() {
  final journal = JournalRepository.instance;
  const old = 'me/j1.jpg';

  setUpAll(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    SharedPreferences.setMockInitialValues({});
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
    rows.clear();
    photos
      ..clear()
      ..add(old);
    copyWorks = removeWorks = deleteWorks = true;
    await _signIn();
  });

  test('a photo keeps its address while the entry stays shared', () async {
    expect(await journal.save(_entry('shared', old)), isTrue);
    expect(await journal.save(_entry('shared', old)), isTrue);
    expect(rows['j1']!['photo_path'], old);
    expect(photos, {old});
  });

  test(
    'failed cloud deletion preserves the editable local copy and photo',
    () async {
      final entry = _entry('shared', old);
      expect(await journal.save(entry), isTrue);
      deleteWorks = false;
      await expectLater(journal.delete(entry), throwsStateError);
      final prefs = await SharedPreferences.getInstance();
      final cached =
          jsonDecode(prefs.getString('tourathi.journal.v2.me')!) as List;
      expect(cached.single['id'], 'j1');
      expect(rows.keys, ['j1']);
      expect(photos, {old});
      deleteWorks = true;
      await journal.delete(entry);
      expect(rows, isEmpty);
      expect(photos, isEmpty);
    },
  );

  test('made private again, the old address stops working', () async {
    await journal.save(_entry('shared', old));
    expect(await journal.save(_entry('private', old)), isTrue);
    final now = rows['j1']!['photo_path'] as String;
    expect(rows['j1']!['visibility'], 'private');
    expect(now, matches(RegExp(r'^me/j1-[0-9a-f]{32}\.jpg$')));
    expect(photos, {now});
    expect((await journal.loadMine()).single.photoPath, now);
  });

  test('if moving the photo fails, the entry is private at once and the '
      'photo follows later', () async {
    await journal.save(_entry('shared', old));
    copyWorks = false;
    expect(await journal.save(_entry('private', old)), isFalse);
    expect(rows['j1']!['visibility'], 'private');
    expect(photos, {old}, reason: 'the only copy must not be deleted');
    expect(await journal.syncPending(), isFalse);

    copyWorks = true;
    expect(await journal.syncPending(), isTrue);
    expect(rows['j1']!['photo_path'], isNot(old));
    expect(photos, {rows['j1']!['photo_path']});
  });

  test('if deleting the old photo fails, it is tried again', () async {
    await journal.save(_entry('shared', old));
    removeWorks = false;
    await journal.save(_entry('private', old));
    expect(photos, hasLength(2));
    removeWorks = true;
    await journal.syncPending();
    expect(photos, {rows['j1']!['photo_path']});
  });

  test('a replaced, removed or deleted photo does not stay online', () async {
    await journal.save(_entry('shared', old));
    final next = await journal.uploadPhoto('j1', [1, 2, 3]);
    expect(next, isNot(old));
    await journal.save(_entry('shared', next));
    expect(photos, {next});
    await journal.save(_entry('shared', null));
    expect(photos, isEmpty);

    final last = await journal.uploadPhoto('j1', [1, 2, 3]);
    await journal.save(_entry('shared', last));
    await journal.delete(_entry('shared', last));
    expect(rows, isEmpty);
    expect(photos, isEmpty);
  });

  test('the rebuild file contains every database file', () {
    String flat(File file) =>
        file.readAsStringSync().replaceAll(RegExp(r'\s+'), ' ').trim();
    final all = flat(File('supabase/rebuild_new_project.sql'));
    final files = Directory('supabase')
        .listSync(recursive: true)
        .whereType<File>()
        .where((f) => f.path.endsWith('.sql') && !f.path.contains('rebuild_'));
    expect(files.length, 27);
    for (final file in files) {
      // The photo file has its own begin and commit; the rebuild file has one.
      final text = flat(file)
          .replaceAll('\uFEFF', '')
          .replaceAll(' begin; ', ' ')
          .replaceAll(' commit;', '');
      expect(all.contains(text), isTrue, reason: file.path);
    }
  });
}
