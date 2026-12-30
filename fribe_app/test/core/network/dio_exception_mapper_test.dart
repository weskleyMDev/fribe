import 'dart:ui';

import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/network_exception.dart';
import 'package:fribe_app/core/errs/serialization_exception.dart';
import 'package:fribe_app/core/errs/unexpected_exception.dart';
import 'package:fribe_app/core/localization/generated/app_localizations.dart';
import 'package:fribe_app/core/network/dio_exception_mapper.dart';

void main() {
  late S l10n;

  setUp(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    l10n = await S.delegate.load(const Locale('en'));
  });

  DioException createException({
    DioExceptionType type = DioExceptionType.badResponse,
    int? statusCode,
    Object? data,
    Object? error,
    String path = '/api/test',
    String method = 'GET',
  }) {
    final requestOptions = RequestOptions(path: path, method: method);

    return DioException(
      requestOptions: requestOptions,
      type: type,
      response: statusCode == null
          ? null
          : Response(
              requestOptions: requestOptions,
              statusCode: statusCode,
              data: data,
            ),
      error: error,
    );
  }

  group('DioExceptionMapper', () {
    group('API exceptions', () {
      test('maps valid API response fields', () {
        final original = createException(
          statusCode: 422,
          data: {
            'message': 'Validation failed',
            'error': 'VALIDATION_ERROR',
            'error_type': 'VALIDATION',
          },
        );

        final stackTrace = StackTrace.current;

        final result = DioExceptionMapper.map(original, l10n, stackTrace);

        expect(result, isA<ApiException>());

        final exception = result as ApiException;

        expect(exception.message, 'Validation failed');
        expect(exception.error, 'VALIDATION_ERROR');
        expect(exception.errorType, 'VALIDATION');
        expect(exception.statusCode, 422);
        expect(exception.path, '/api/test');
        expect(exception.method, 'GET');
        expect(exception.cause, same(original));
        expect(exception.stackTrace, same(stackTrace));
      });

      test('uses fallback when response data is null', () {
        final original = createException(statusCode: 500);

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<ApiException>());
        expect(result.message, isNotEmpty);
        expect((result as ApiException).statusCode, 500);
        expect(result.cause, same(original));
      });

      test('uses fallback when response data is a String', () {
        final original = createException(
          statusCode: 500,
          data: 'Internal server error',
        );

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<ApiException>());
        expect((result as ApiException).statusCode, 500);
      });

      test('uses fallback when response data is a List', () {
        final original = createException(
          statusCode: 422,
          data: ['invalid', 'request'],
        );

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<ApiException>());
        expect((result as ApiException).statusCode, 422);
      });

      test('uses fallback when message is missing', () {
        final original = createException(
          statusCode: 400,
          data: {'error': 'BAD_REQUEST'},
        );

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<ApiException>());
        expect((result as ApiException).error, 'BAD_REQUEST');
        expect(result.message, isNotEmpty);
      });

      test('uses fallback when message is empty', () {
        final original = createException(
          statusCode: 400,
          data: {'message': '   '},
        );

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<ApiException>());
        expect(result.message, isNotEmpty);
      });

      test('ignores fields with incorrect types', () {
        final original = createException(
          statusCode: 422,
          data: {
            'message': 'Validation error',
            'error': 123,
            'error_type': false,
          },
        );

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<ApiException>());

        final exception = result as ApiException;

        expect(exception.message, 'Validation error');
        expect(exception.error, isNull);
        expect(exception.errorType, isNull);
      });
    });

    group('Network exceptions', () {
      final networkTypes = <DioExceptionType>[
        DioExceptionType.connectionTimeout,
        DioExceptionType.sendTimeout,
        DioExceptionType.receiveTimeout,
        DioExceptionType.transformTimeout,
        DioExceptionType.connectionError,
        DioExceptionType.badCertificate,
      ];

      for (final type in networkTypes) {
        test('maps $type to NetworkException', () {
          final original = createException(type: type);

          final stackTrace = StackTrace.current;

          final result = DioExceptionMapper.map(original, l10n, stackTrace);

          expect(result, isA<NetworkException>());
          expect(result.message, isNotEmpty);
          expect(result.cause, same(original));
          expect(result.stackTrace, same(stackTrace));

          final exception = result as NetworkException;

          expect(exception.path, '/api/test');
          expect(exception.method, 'GET');
        });
      }
    });

    group('Serialization exceptions', () {
      test('maps TypeError to SerializationException', () {
        final original = createException(
          type: DioExceptionType.unknown,
          error: TypeError(),
        );

        final stackTrace = StackTrace.current;

        final result = DioExceptionMapper.map(original, l10n, stackTrace);

        expect(result, isA<SerializationException>());
        expect(result.cause, isA<TypeError>());
        expect(result.stackTrace, same(stackTrace));
      });

      test('maps FormatException to SerializationException', () {
        final original = createException(
          type: DioExceptionType.unknown,
          error: const FormatException('Invalid JSON'),
        );

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<SerializationException>());
        expect(result.cause, isA<FormatException>());
      });
    });

    group('Unexpected exceptions', () {
      test('maps unknown errors to UnexpectedException', () {
        final original = createException(
          type: DioExceptionType.unknown,
          error: Exception('Unexpected failure'),
        );

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<UnexpectedException>());
        expect(result.message, isNotEmpty);
        expect(result.cause, same(original.error));
      });

      test('maps unknown errors without a cause', () {
        final original = createException(type: DioExceptionType.unknown);

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<UnexpectedException>());
        expect(result.cause, same(original));
      });
    });

    group('Cancellation', () {
      test('maps cancellation to UnexpectedException', () {
        final original = createException(type: DioExceptionType.cancel);

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<UnexpectedException>());
        expect(result.cause, same(original));
      });
    });

    group('HTTP status preservation', () {
      for (final statusCode in [401, 403, 404, 409, 422, 500]) {
        test('preserves HTTP $statusCode', () {
          final original = createException(
            statusCode: statusCode,
            data: {'message': 'API error'},
          );

          final result = DioExceptionMapper.map(
            original,
            l10n,
            StackTrace.current,
          );

          expect(result, isA<ApiException>());
          expect((result as ApiException).statusCode, statusCode);
        });
      }
    });

    group('Request metadata', () {
      test('preserves request path and method', () {
        final original = createException(
          path: '/admin/categories/',
          method: 'POST',
        );

        final result = DioExceptionMapper.map(
          original,
          l10n,
          StackTrace.current,
        );

        expect(result, isA<ApiException>());

        final exception = result as ApiException;

        expect(exception.path, '/admin/categories/');
        expect(exception.method, 'POST');
      });
    });
  });
}
