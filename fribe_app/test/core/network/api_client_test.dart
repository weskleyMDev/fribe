import 'dart:async';
import 'dart:convert';
import 'dart:ui';

import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/config/app_settings.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/serialization_exception.dart';
import 'package:fribe_app/core/localization/generated/app_localizations.dart';
import 'package:fribe_app/core/localization/localization_service.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/core/storage/session_storage.dart';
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
  late ApiClient client;
  late MockFlutterSecureStorage secureStorage;
  late S l10n;

  ResponseBody response(int statusCode, {Object? data}) {
    return ResponseBody.fromString(
      jsonEncode(data ?? {'message': 'Test error'}),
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

    final storage = SessionStorage(storage: secureStorage);

    client = ApiClient(
      LocalizationService(l10n),
      const AppSettings(
        baseUrl: 'https://api.test.com',
        originUrl: 'https://test.com',
        cookieName: 'session',
      ),
      storage: storage,
    );

    client.dio.httpClientAdapter = MockHttpClientAdapter(
      handler ?? (_) async => response(200, data: {'success': true}),
    );
  }

  setUpAll(() {
    registerFallbackValue(RequestOptions(path: '/test'));
  });

  setUp(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    l10n = await S.delegate.load(const Locale('en'));
  });

  group('ApiClient requests', () {
    test('GET returns successful response', () async {
      await createClient();

      final result = await client.get<Map<String, dynamic>>('/users');

      expect(result.statusCode, 200);
      expect(result.data?['success'], true);
    });

    test('POST returns successful response', () async {
      await createClient();

      final result = await client.post<Map<String, dynamic>>(
        '/users',
        data: {'name': 'Test'},
      );

      expect(result.statusCode, 200);
    });

    test('PATCH returns successful response', () async {
      await createClient();

      final result = await client.patch<Map<String, dynamic>>(
        '/users/1',
        data: {'name': 'Updated User'},
      );

      expect(result.statusCode, 200);
      expect(result.data?['success'], true);
    });

    test('PATCH sends data and query parameters', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;

          return response(200, data: {'success': true});
        },
      );

      await client.patch<Map<String, dynamic>>(
        '/users/1',
        data: {'name': 'Updated User'},
        queryParameters: {'notify': true},
      );

      expect(capturedRequest?.method, 'PATCH');
      expect(capturedRequest?.data, {'name': 'Updated User'});
      expect(capturedRequest?.queryParameters, {'notify': true});
    });

    test('DELETE returns successful response', () async {
      await createClient();

      final result = await client.delete<Map<String, dynamic>>('/users/1');

      expect(result.statusCode, 200);
    });
  });

  group('HTTP error handling', () {
    for (final statusCode in [401, 403, 404, 409, 422, 500]) {
      test('maps HTTP $statusCode to ApiException', () async {
        await createClient(handler: (_) async => response(statusCode));

        await expectLater(
          client.get<Map<String, dynamic>>('/test'),
          throwsA(
            isA<ApiException>().having(
              (error) => error.statusCode,
              'statusCode',
              statusCode,
            ),
          ),
        );
      });
    }

    test('preserves API error fields', () async {
      await createClient(
        handler: (_) async => response(
          422,
          data: {
            'message': 'Validation failed',
            'error': 'VALIDATION_ERROR',
            'error_type': 'VALIDATION',
            'path': '/users',
          },
        ),
      );

      await expectLater(
        client.post<Map<String, dynamic>>('/users', data: {}),
        throwsA(
          isA<ApiException>()
              .having((e) => e.message, 'message', 'Validation failed')
              .having((e) => e.error, 'error', 'VALIDATION_ERROR')
              .having((e) => e.errorType, 'errorType', 'VALIDATION')
              .having((e) => e.statusCode, 'statusCode', 422)
              .having((e) => e.path, 'path', '/users'),
        ),
      );
    });
  });

  group('Unauthorized handling', () {
    test('invalidates session on first 401', () async {
      await createClient(handler: (_) async => response(401));

      var unauthorizedCalls = 0;

      client.onUnauthorized = () async {
        unauthorizedCalls++;
      };

      await expectLater(
        client.get<Map<String, dynamic>>('/protected'),
        throwsA(isA<ApiException>()),
      );

      expect(unauthorizedCalls, 1);
    });

    test('does not invalidate session more than once', () async {
      await createClient(handler: (_) async => response(401));

      var unauthorizedCalls = 0;

      client.onUnauthorized = () async {
        unauthorizedCalls++;
      };

      for (var i = 0; i < 3; i++) {
        await expectLater(
          client.get<Map<String, dynamic>>('/protected'),
          throwsA(isA<ApiException>()),
        );
      }

      expect(unauthorizedCalls, 1);
    });

    test('skipUnauthorizedHandler prevents invalidation', () async {
      await createClient(handler: (_) async => response(401));

      var unauthorizedCalls = 0;

      client.onUnauthorized = () async {
        unauthorizedCalls++;
      };

      await expectLater(
        client.get<Map<String, dynamic>>(
          '/protected',
          options: Options(extra: {'skipUnauthorizedHandler': true}),
        ),
        throwsA(isA<ApiException>()),
      );

      expect(unauthorizedCalls, 0);
    });

    test('resetSessionInvalidation allows a new invalidation', () async {
      await createClient(handler: (_) async => response(401));

      var unauthorizedCalls = 0;

      client.onUnauthorized = () async {
        unauthorizedCalls++;
      };

      await expectLater(
        client.get<Map<String, dynamic>>('/protected'),
        throwsA(isA<ApiException>()),
      );

      client.resetSessionInvalidation();

      await expectLater(
        client.get<Map<String, dynamic>>('/protected'),
        throwsA(isA<ApiException>()),
      );

      expect(unauthorizedCalls, 2);
    });

    test(
      'multiple simultaneous 401 responses share one invalidation',
      () async {
        const requestCount = 10;

        final allRequestsReceived = Completer<void>();
        final unauthorizedStarted = Completer<void>();
        final releaseUnauthorized = Completer<void>();

        var receivedRequests = 0;
        var unauthorizedCalls = 0;

        await createClient(
          handler: (_) async {
            receivedRequests++;

            if (receivedRequests == requestCount) {
              allRequestsReceived.complete();
            }

            return response(401);
          },
        );

        client.onUnauthorized = () async {
          unauthorizedCalls++;

          if (!unauthorizedStarted.isCompleted) {
            unauthorizedStarted.complete();
          }

          await releaseUnauthorized.future;
        };

        final requests = List.generate(requestCount, (index) async {
          try {
            await client.get<Map<String, dynamic>>('/protected/$index');
          } on ApiException {
            // Expected HTTP error.
          }
        });

        await allRequestsReceived.future;
        await unauthorizedStarted.future;

        expect(unauthorizedCalls, 1);

        releaseUnauthorized.complete();

        await Future.wait(requests);

        expect(unauthorizedCalls, 1);
      },
    );
  });

  group('Session lifecycle', () {
    test('clearSession removes stored CSRF token', () async {
      await createClient();

      await client.clearSession();

      verify(() => secureStorage.delete(key: 'csrf_token')).called(1);
    });
  });

  group('Response processing errors', () {
    test(
      'maps JSON list type mismatch to serialization ApiException',
      () async {
        await createClient(
          handler: (_) async => response(
            200,
            data: [
              {'id': 1, 'name': 'Aves'},
            ],
          ),
        );

        await expectLater(
          client.get<List<Map<String, dynamic>>>('/categories'),
          throwsA(
            isA<SerializationException>()
                .having((error) => error.cause, 'cause', isA<TypeError>())
                .having((error) => error.stackTrace, 'stackTrace', isNotNull),
          ),
        );
      },
    );

    test('preserves original Dio exception and stack trace', () async {
      await createClient(handler: (_) async => response(500));

      try {
        await client.get<Map<String, dynamic>>('/test');
        fail('Expected ApiException');
      } on ApiException catch (error) {
        expect(error.cause, isA<DioException>());
        expect(error.stackTrace, isNotNull);

        final dioError = error.cause! as DioException;

        expect(dioError.response?.statusCode, 500);
      }
    });
  });

  group('Request headers', () {
    test('sends default Accept and Origin headers', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;
          return response(200, data: {'success': true});
        },
      );

      await client.get<Map<String, dynamic>>('/users');

      expect(capturedRequest?.headers['Accept'], 'application/json');

      if (!kIsWeb) {
        expect(capturedRequest?.headers['Origin'], 'https://test.com');
      }
    });
  });

  group('CSRF handling', () {
    test('sends CSRF token on unsafe requests', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;
          return response(200, data: {'success': true});
        },
      );

      when(() => secureStorage.read(key: 'csrf_token'))
          .thenAnswer((_) async => 'test-csrf-token');

      await client.post<Map<String, dynamic>>('/users', data: {'name': 'Test'});

      expect(capturedRequest?.headers['X-CSRF-Token'], 'test-csrf-token');
    });

    test('does not send CSRF token when skipCsrf is enabled', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;
          return response(200, data: {'success': true});
        },
      );

      when(() => secureStorage.read(key: 'csrf_token'))
          .thenAnswer((_) async => 'test-csrf-token');

      await client.post<Map<String, dynamic>>(
        '/users',
        data: {'name': 'Test'},
        options: Options(extra: {'skipCsrf': true}),
      );

      expect(capturedRequest?.headers['X-CSRF-Token'], isNull);
    });

    test('does not send CSRF token on safe requests', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;
          return response(200, data: {'success': true});
        },
      );

      when(() => secureStorage.read(key: 'csrf_token'))
          .thenAnswer((_) async => 'test-csrf-token');

      await client.get<Map<String, dynamic>>('/users');

      expect(capturedRequest?.headers['X-CSRF-Token'], isNull);
    });
  });

  group('Unauthorized error resilience', () {
    test('preserves original API error when callback fails', () async {
      await createClient(handler: (_) async => response(401));

      client.onUnauthorized = () async {
        throw StateError('Session callback failed');
      };

      await expectLater(
        client.get<Map<String, dynamic>>('/protected'),
        throwsA(
          isA<ApiException>().having(
            (error) => error.statusCode,
            'statusCode',
            401,
          ),
        ),
      );
    });

    test('calls unauthorized callback when session cleanup fails', () async {
      await createClient(handler: (_) async => response(401));

      when(() => secureStorage.delete(key: 'csrf_token')).thenAnswer((_) async {
        throw StateError('Storage cleanup failed');
      });

      var unauthorizedCalls = 0;

      client.onUnauthorized = () async {
        unauthorizedCalls++;
      };

      await expectLater(
        client.get<Map<String, dynamic>>('/protected'),
        throwsA(isA<ApiException>()),
      );

      expect(unauthorizedCalls, 1);
    });
  });
}
