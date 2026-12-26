import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'package:tourathi/core/auth/role_access.dart';

void main() {
  setUp(() => SharedPreferences.setMockInitialValues({}));

  test('only recognized transport failures permit offline recovery', () {
    expect(RoleAccess.isConnectionProblem(TimeoutException('timeout')), isTrue);
    expect(
      RoleAccess.isConnectionProblem(http.ClientException('offline')),
      isTrue,
    );
    expect(
      RoleAccess.isConnectionProblem(
        AuthRetryableFetchException(message: 'offline'),
      ),
      isTrue,
    );
    expect(
      RoleAccess.isConnectionProblem(
        const PostgrestException(message: 'denied'),
      ),
      isFalse,
    );
    expect(
      RoleAccess.isConnectionProblem(const AuthException('denied')),
      isFalse,
    );
    expect(
      RoleAccess.isConnectionProblem(const FormatException('bad data')),
      isFalse,
    );
    expect(RoleAccess.isConnectionProblem(Exception('unexpected')), isFalse);
    expect(RoleAccess.isConnectionProblem(StateError('bad state')), isFalse);
  });

  test(
    'an unexpected failure clears a previously confirmed visitor role',
    () async {
      Future<RoleAnswer> resolve(Future<String> Function() fetch) =>
          RoleAccess.resolve(userId: 'test-user', fetch: fetch);
      await resolve(() async => 'tourist');
      await expectLater(
        resolve(() async => throw const FormatException('bad data')),
        throwsA(isA<FormatException>()),
      );
      await expectLater(
        resolve(() async => throw http.ClientException('offline')),
        throwsA(isA<http.ClientException>()),
      );
    },
  );
}
