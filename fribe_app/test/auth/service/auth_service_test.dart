import 'dart:convert';
import 'dart:typed_data';
import 'dart:ui';

import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/config/app_settings.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/localization/generated/app_localizations.dart';
import 'package:fribe_app/core/localization/localization_service.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/core/storage/session_storage.dart';
import 'package:fribe_app/models/auth/login_response.dart';
import 'package:fribe_app/models/role.dart';
import 'package:fribe_app/models/user.dart';
import 'package:fribe_app/services/auth_service.dart';
import 'package:mocktail/mocktail.dart';

class MockFlutterSecureStorage extends Mock implements FlutterSecureStorage;

class MockHttpClientAdapter implements HttpClientAdapter {
  new(this.handler);

  final Future<ResponseBody> Function(RequestOptions options) handler;

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) {
    return handler(options);
  }

  @override
  void close({bool force = false}) {}
}

void main() {
  late ApiClient apiClient;
  late AuthService authService;
  late MockFlutterSecureStorage secureStorage;
  late SessionStorage storage;
  late S l10n;

  const csrfToken = 'test-csrf-token';

  final userJson = {
    'id': 1,
    'name': 'Test User',
    'email': 'test@example.com',
    'created_at': '2025-01-15T10:30:00Z',
    'role': {'name': 'admin', 'description': 'Administrator'},
  };

  ResponseBody response(int statusCode, {Object? data}) {
    return ResponseBody.fromString(
      jsonEncode(data ?? <String, dynamic>{}),
      statusCode,
      headers: {
        Headers.contentTypeHeader: ['application/json'],
      },
    );
  }

  Future<void> createClient({
    Future<ResponseBody> Function(RequestOptions options)? handler,
  }) async {
    secureStorage = MockFlutterSecureStorage();

    when(() => secureStorage.read(key: any(named: 'key')))
        .thenAnswer((_) async => null);

    when(() => secureStorage.delete(key: any(named: 'key')))
        .thenAnswer((_) async {});

    when(
      () => secureStorage.write(
        key: any(named: 'key'),
        value: any(named: 'value'),
      ),
    ).thenAnswer((_) async {});

    storage = SessionStorage(storage: secureStorage);

    apiClient = ApiClient(
      LocalizationService(l10n),
      const AppSettings(
        baseUrl: 'https://api.test.com',
        originUrl: 'https://test.com',
        cookieName: 'session',
      ),
      storage: storage,
    );

    apiClient.dio.httpClientAdapter = MockHttpClientAdapter(
      handler ?? (_) async => response(200, data: {'success': true}),
    );

    authService = AuthService(apiClient: apiClient, storage: storage);
  }

  setUp(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    l10n = await S.delegate.load(const Locale('en'));
  });

  group('AuthService login', () {
    test('sends credentials and returns login response', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;

          return response(200, data: {'csrf_token': csrfToken});
        },
      );

      final result = await authService.login(
        email: 'test@example.com',
        password: 'password123',
      );

      expect(result, const LoginSuccessResponse(csrfToken: csrfToken));

      expect(capturedRequest?.method, 'POST');
      expect(capturedRequest?.path, '/auth/login');
      expect(capturedRequest?.data, {
        'email': 'test@example.com',
        'password': 'password123',
      });
    });

    test('skips CSRF and unauthorized handling during login', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;

          return response(200, data: {'csrf_token': csrfToken});
        },
      );

      var unauthorizedCalls = 0;

      apiClient.onUnauthorized = () async {
        unauthorizedCalls++;
      };

      await authService.login(
        email: 'test@example.com',
        password: 'password123',
      );

      expect(capturedRequest?.extra['skipCsrf'], true);
      expect(capturedRequest?.extra['skipUnauthorizedHandler'], true);

      expect(capturedRequest?.headers['X-CSRF-Token'], isNull);

      expect(unauthorizedCalls, 0);
    });

    test('saves CSRF token received from server', () async {
      await createClient(
        handler: (_) async => response(200, data: {'csrf_token': csrfToken}),
      );

      await authService.login(
        email: 'test@example.com',
        password: 'password123',
      );

      verify(() => secureStorage.write(key: 'csrf_token', value: csrfToken))
          .called(1);
    });

    test('propagates HTTP errors without saving CSRF token', () async {
      await createClient(
        handler: (_) async =>
            response(401, data: {'message': 'Invalid credentials'}),
      );

      await expectLater(
        authService.login(
          email: 'test@example.com',
          password: 'wrong-password',
        ),
        throwsA(
          isA<ApiException>()
              .having((error) => error.statusCode, 'statusCode', 401)
              .having(
                (error) => error.message,
                'message',
                'Invalid credentials',
              ),
        ),
      );

      verifyNever(
        () => secureStorage.write(
          key: 'csrf_token',
          value: any(named: 'value'),
        ),
      );
    });

    test('does not save token when response is missing csrf_token', () async {
      await createClient(
        handler: (_) async => response(200, data: {'success': true}),
      );

      await expectLater(
        authService.login(email: 'test@example.com', password: 'password123'),
        throwsA(isA<TypeError>()),
      );

      verifyNever(
        () => secureStorage.write(
          key: 'csrf_token',
          value: any(named: 'value'),
        ),
      );
    });

    test('clears session when saving CSRF token fails', () async {
      await createClient(
        handler: (_) async => response(200, data: {'csrf_token': csrfToken}),
      );

      final storageError = StateError('Secure storage failed');

      when(() => secureStorage.write(key: 'csrf_token', value: csrfToken))
          .thenThrow(storageError);

      await expectLater(
        authService.login(email: 'test@example.com', password: 'password123'),
        throwsA(same(storageError)),
      );

      verify(() => secureStorage.delete(key: 'csrf_token')).called(1);
    });

    test('preserves original storage exception when cleanup fails', () async {
      await createClient(
        handler: (_) async => response(200, data: {'csrf_token': csrfToken}),
      );

      final storageError = StateError('Token persistence failed');

      when(() => secureStorage.write(key: 'csrf_token', value: csrfToken))
          .thenThrow(storageError);

      when(() => secureStorage.delete(key: 'csrf_token'))
          .thenThrow(StateError('Cleanup failed'));

      await expectLater(
        authService.login(email: 'test@example.com', password: 'password123'),
        throwsA(same(storageError)),
      );
    });
  });

  group('AuthService getMe', () {
    test('returns authenticated user', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;

          return response(200, data: userJson);
        },
      );

      final result = await authService.getMe();

      expect(
        result,
        User(
          id: 1,
          name: 'Test User',
          email: 'test@example.com',
          createdAt: DateTime.parse('2025-01-15T10:30:00Z'),
          role: const Role(name: 'admin', description: 'Administrator'),
        ),
      );

      expect(capturedRequest?.method, 'GET');
      expect(capturedRequest?.path, '/users/me');
    });

    test('propagates HTTP errors', () async {
      await createClient(
        handler: (_) async => response(401, data: {'message': 'Unauthorized'}),
      );

      await expectLater(
        authService.getMe(),
        throwsA(
          isA<ApiException>().having(
            (error) => error.statusCode,
            'statusCode',
            401,
          ),
        ),
      );
    });

    test('propagates malformed user response', () async {
      await createClient(
        handler: (_) async => response(
          200,
          data: {
            'id': 'invalid',
            'name': 'Test User',
            'email': 'test@example.com',
            'created_at': '2025-01-15T10:30:00Z',
            'role': {'name': 'admin', 'description': 'Administrator'},
          },
        ),
      );

      await expectLater(authService.getMe(), throwsA(isA<TypeError>()));
    });
  });

  group('AuthService logout', () {
    test('sends logout request and clears session after success', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;

          return response(200);
        },
      );

      await storage.saveCsrfToken(csrfToken);

      await authService.logout();

      expect(capturedRequest?.method, 'POST');
      expect(capturedRequest?.path, '/auth/logout');

      verify(() => secureStorage.delete(key: 'csrf_token')).called(1);
    });

    test('does not clear session when logout request fails', () async {
      await createClient(
        handler: (_) async => response(500, data: {'message': 'Server error'}),
      );

      await storage.saveCsrfToken(csrfToken);

      await expectLater(authService.logout(), throwsA(isA<ApiException>()));

      verifyNever(() => secureStorage.delete(key: 'csrf_token'));
    });

    test('propagates storage error after successful logout', () async {
      await createClient();

      await storage.saveCsrfToken(csrfToken);

      final storageError = StateError('Storage cleanup failed');

      when(() => secureStorage.delete(key: 'csrf_token'))
          .thenThrow(storageError);

      await expectLater(authService.logout(), throwsA(same(storageError)));
    });
  });

  group('AuthService revokeAllSessions', () {
    test('sends DELETE request and clears session after success', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;

          return response(200);
        },
      );

      await storage.saveCsrfToken(csrfToken);

      await authService.revokeAllSessions();

      expect(capturedRequest?.method, 'DELETE');
      expect(capturedRequest?.path, '/auth/sessions');

      verify(() => secureStorage.delete(key: 'csrf_token')).called(1);
    });

    test('does not clear session when revoke request fails', () async {
      await createClient(
        handler: (_) async => response(500, data: {'message': 'Server error'}),
      );

      await storage.saveCsrfToken(csrfToken);

      await expectLater(
        authService.revokeAllSessions(),
        throwsA(isA<ApiException>()),
      );

      verifyNever(() => secureStorage.delete(key: 'csrf_token'));
    });
  });

  group('AuthService clearSession', () {
    test('clearSession clears stored CSRF token', () async {
      await createClient();

      var storedToken = 'test-csrf-token';

      when(() => secureStorage.read(key: 'csrf_token'))
          .thenAnswer((_) async => storedToken);

      when(() => secureStorage.delete(key: 'csrf_token')).thenAnswer((_) async {
        storedToken = '';
      });

      expect(await storage.hasCsrfToken(), isTrue);

      await apiClient.clearSession();

      expect(await storage.hasCsrfToken(), isFalse);

      verify(() => secureStorage.delete(key: 'csrf_token')).called(1);
    });
  });
}
