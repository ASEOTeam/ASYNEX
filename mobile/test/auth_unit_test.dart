import 'dart:convert';

import 'package:asynex_mobile/core/network/api_client.dart';
import 'package:asynex_mobile/core/network/api_exception.dart';
import 'package:asynex_mobile/features/auth/application/auth_controller.dart';
import 'package:asynex_mobile/features/auth/data/auth_models.dart';
import 'package:asynex_mobile/features/auth/data/token_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

import 'helpers.dart';

void main() {
  group('Models', () {
    test('LoginResult parses the documented login response', () {
      final result = LoginResult.fromJson({
        'refresh': 'r',
        'access': 'a',
        'user': {
          'id': '550e8400-e29b-41d4-a716-446655440000',
          'login_id': 'STU2026500',
          'email': 'student@asynex.uz',
          'first_name': 'Aziz',
          'last_name': 'Karimov',
          'user_type': 'student',
          'is_active': true,
          'is_staff': false,
          'last_login': '2026-11-17T10:15:00+05:00',
          'created_at': '2026-11-14T09:00:00+05:00',
        },
      });
      expect(result.tokens.access, 'a');
      expect(result.tokens.refresh, 'r');
      expect(result.user.fullName, 'Aziz Karimov');
      expect(result.user.isStudent, isTrue);
      expect(result.user.lastLogin, isNotNull);
    });

    test('ApiException reads detail and field errors', () {
      final detail = ApiException.fromResponse(400, {
        'detail': 'This activation code has expired.',
      });
      expect(detail.message, 'This activation code has expired.');

      final field = ApiException.fromResponse(400, {
        'new_password': ['Too short.'],
      });
      expect(field.message, 'Too short.');
      expect(field.fieldErrors['new_password'], ['Too short.']);

      expect(ApiException.fromResponse(429, null).statusCode, 429);
    });
  });

  group('AuthRepository + MockBackend (contract flow)', () {
    test('activate → login → me → logout', () async {
      final s = TestStack();

      final activation = await s.repository.activate(
        loginId: pendingLoginId,
        activationCode: activationCode,
        newPassword: 'NewStrongPass!1',
      );
      expect(activation.status, 'activated');
      expect(activation.isActive, isTrue);

      final user = await s.repository.login(
        loginId: pendingLoginId,
        password: 'NewStrongPass!1',
      );
      expect(user.loginId, pendingLoginId);
      expect(await s.storage.read(), isNotNull);

      final me = await s.repository.me();
      expect(me.loginId, pendingLoginId);

      await s.repository.logout();
      expect(await s.storage.read(), isNull);
    });

    test('activation errors follow the contract', () async {
      final s = TestStack();
      await expectLater(
        s.repository.activate(
          loginId: pendingLoginId,
          activationCode: 'WRONG',
          newPassword: 'NewStrongPass!1',
        ),
        throwsA(
          isA<ApiException>().having(
            (e) => e.message,
            'message',
            'Invalid login ID or activation code.',
          ),
        ),
      );
      await expectLater(
        s.repository.activate(
          loginId: pendingLoginId,
          activationCode: activationCode,
          newPassword: 'short',
        ),
        throwsA(
          isA<ApiException>().having(
            (e) => e.fieldErrors.containsKey('new_password'),
            'has new_password error',
            isTrue,
          ),
        ),
      );
    });

    test('inactive account cannot log in before activation', () async {
      final s = TestStack();
      await expectLater(
        s.repository.login(loginId: pendingLoginId, password: 'anything'),
        throwsA(isA<ApiException>().having((e) => e.statusCode, 'status', 401)),
      );
      expect(await s.storage.read(), isNull);
    });
  });

  group('ApiClient token refresh', () {
    test('expired access token is refreshed and request retried', () async {
      final s = TestStack();
      await s.repository.login(loginId: validLoginId, password: validPassword);
      final before = await s.storage.read();

      s.backend.expireAccessTokens();
      final me = await s.repository.me();

      expect(me.loginId, validLoginId);
      final after = await s.storage.read();
      expect(after!.access, isNot(before!.access));
      expect(after.refresh, isNot(before.refresh)); // rotation
    });

    test(
      'logout after access expiry sends the rotated refresh token',
      () async {
        final s = TestStack();
        await s.repository.login(
          loginId: validLoginId,
          password: validPassword,
        );
        s.backend.expireAccessTokens();

        // Refreshdan keyin tana yangi (rotatsiya qilingan) refresh token bilan
        // qayta yasalishi kerak, aks holda server 400 qaytaradi.
        final response = await s.api.post(
          '/auth/logout/',
          bodyFromTokens: (t) => {'refresh': t.refresh},
          authenticated: true,
        );
        expect(response['status'], 'logged_out');
      },
    );

    test('concurrent 401s trigger a single refresh call', () async {
      final storage = InMemoryTokenStorage();
      await storage.save(const AuthTokens(access: 'old', refresh: 'r1'));
      var refreshCalls = 0;

      final client = MockClient((request) async {
        if (request.url.path.endsWith('/auth/refresh/')) {
          refreshCalls++;
          await Future<void>.delayed(const Duration(milliseconds: 10));
          return http.Response(
            jsonEncode({'access': 'new', 'refresh': 'r2'}),
            200,
          );
        }
        final auth = request.headers['Authorization'];
        if (auth == 'Bearer new') return http.Response('{"ok":true}', 200);
        return http.Response('{"detail":"expired"}', 401);
      });

      final api = ApiClient(
        baseUrl: 'http://x/api/v1',
        tokenStorage: storage,
        httpClient: client,
      );
      final results = await Future.wait([
        api.get('/a/'),
        api.get('/b/'),
        api.get('/c/'),
      ]);

      expect(results.every((r) => r['ok'] == true), isTrue);
      expect(refreshCalls, 1);
    });

    test('invalid refresh token clears session and notifies', () async {
      final s = TestStack();
      await s.controller.login(validLoginId, validPassword);
      expect(s.controller.status, AuthStatus.authenticated);

      // Refresh token ham yaroqsiz bo'lib qoladi.
      await s.storage.save(const AuthTokens(access: 'bad', refresh: 'bad'));

      await expectLater(s.repository.me(), throwsA(isA<ApiException>()));
      expect(await s.storage.read(), isNull);
      expect(s.controller.status, AuthStatus.unauthenticated);
      expect(s.controller.takeSessionMessage(), isNotNull);
    });

    test('network failure becomes a friendly ApiException', () async {
      final api = ApiClient(
        baseUrl: 'http://x/api/v1',
        tokenStorage: InMemoryTokenStorage(),
        httpClient: MockClient((_) => throw http.ClientException('offline')),
      );
      await expectLater(
        api.post('/auth/login/', body: {}),
        throwsA(
          isA<ApiException>().having((e) => e.statusCode, 'status', null),
        ),
      );
    });
  });

  group('AuthController', () {
    test('bootstrap without tokens → unauthenticated', () async {
      final s = TestStack();
      await s.controller.bootstrap();
      expect(s.controller.status, AuthStatus.unauthenticated);
    });

    test('bootstrap with saved session restores user', () async {
      final s = TestStack();
      await s.repository.login(loginId: validLoginId, password: validPassword);
      await s.controller.bootstrap();
      expect(s.controller.status, AuthStatus.authenticated);
      expect(s.controller.user?.loginId, validLoginId);
    });

    test('logout clears user and tokens', () async {
      final s = TestStack();
      await s.controller.login(validLoginId, validPassword);
      await s.controller.logout();
      expect(s.controller.status, AuthStatus.unauthenticated);
      expect(s.controller.user, isNull);
      expect(await s.storage.read(), isNull);
    });
  });
}
