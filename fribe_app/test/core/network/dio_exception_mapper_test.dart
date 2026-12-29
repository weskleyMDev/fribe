import 'dart:ui';

import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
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
  }) {
    final requestOptions = RequestOptions(path: '/api/test', method: 'GET');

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
    test('maps valid API response fields', () {
      final original = createException(
        statusCode: 422,
        data: {
          'message': 'Validation failed',
          'error': 'VALIDATION_ERROR',
          'error_type': 'VALIDATION',
          'path': '/api/users',
        },
      );

      final stackTrace = StackTrace.current;

      final result = DioExceptionMapper.map(original, l10n, stackTrace);

      expect(result, isA<ApiException>());
      expect(result.message, 'Validation failed');
      expect(result.error, 'VALIDATION_ERROR');
      expect(result.errorType, 'VALIDATION');
      expect(result.statusCode, 422);
      expect(result.path, '/api/users');
      expect(result.originalException, same(original));
      expect(result.originalStackTrace, same(stackTrace));
    });

    test('uses fallback when response data is null', () {
      final original = createException(statusCode: 500);

      final stackTrace = StackTrace.current;

      final result = DioExceptionMapper.map(original, l10n, stackTrace);

      expect(result, isA<ApiException>());
      expect(result.statusCode, 500);
      expect(result.originalException, same(original));
    });

    test('uses fallback when response data is a String', () {
      final original = createException(
        statusCode: 500,
        data: 'Internal server error',
      );

      final stackTrace = StackTrace.current;

      final result = DioExceptionMapper.map(original, l10n, stackTrace);

      expect(result.statusCode, 500);
      expect(result.originalException, same(original));
    });

    test('uses fallback when response data is a List', () {
      final original = createException(
        statusCode: 422,
        data: ['invalid', 'request'],
      );

      final stackTrace = StackTrace.current;

      final result = DioExceptionMapper.map(original, l10n, stackTrace);

      expect(result.statusCode, 422);
      expect(result.originalException, same(original));
    });

    test('uses fallback when message is missing', () {
      final original = createException(
        statusCode: 400,
        data: {'error': 'BAD_REQUEST'},
      );

      final stackTrace = StackTrace.current;

      final result = DioExceptionMapper.map(original, l10n, stackTrace);

      expect(result.statusCode, 400);
      expect(result.error, isNull);
      expect(result.originalException, same(original));
    });

    test('uses fallback when message is empty', () {
      final original = createException(
        statusCode: 400,
        data: {'message': '   '},
      );

      final stackTrace = StackTrace.current;

      final result = DioExceptionMapper.map(original, l10n, stackTrace);

      expect(result.message, isNotEmpty);
      expect(result.statusCode, 400);
    });

    test('preserves request path when API body has no path', () {
      final original = createException(
        statusCode: 404,
        data: {'message': 'Not found'},
      );

      final stackTrace = StackTrace.current;

      final result = DioExceptionMapper.map(original, l10n, stackTrace);

      expect(result.path, isNull);
      expect(result.originalException?.requestOptions.path, '/api/test');
    });

    test('preserves original stack trace', () {
      final original = createException(statusCode: 500);

      final stackTrace = StackTrace.current;

      final result = DioExceptionMapper.map(original, l10n, stackTrace);

      expect(result.originalStackTrace, same(stackTrace));
    });
  });

  group('DioExceptionType mapping', () {
    final types = <DioExceptionType>[
      DioExceptionType.connectionTimeout,
      DioExceptionType.sendTimeout,
      DioExceptionType.receiveTimeout,
      DioExceptionType.transformTimeout,
      DioExceptionType.connectionError,
      DioExceptionType.badCertificate,
      DioExceptionType.cancel,
      DioExceptionType.badResponse,
      DioExceptionType.unknown,
    ];

    for (final type in types) {
      test('maps $type without throwing', () {
        final original = createException(type: type);

        final stackTrace = StackTrace.current;

        final result = DioExceptionMapper.map(original, l10n, stackTrace);

        expect(result, isA<ApiException>());
        expect(result.message, isNotEmpty);
        expect(result.originalException, same(original));
      });
    }
  });

  group('HTTP status preservation', () {
    for (final statusCode in [401, 403, 404, 409, 422, 500]) {
      test('preserves HTTP $statusCode', () {
        final original = createException(
          statusCode: statusCode,
          data: {'message': 'API error'},
        );

        final stackTrace = StackTrace.current;

        final result = DioExceptionMapper.map(original, l10n, stackTrace);

        expect(result.statusCode, statusCode);
        expect(result.originalException, same(original));
      });
    }
  });

  group('Optional API fields', () {
    test('ignores fields with incorrect types', () {
      final original = createException(
        statusCode: 422,
        data: {
          'message': 'Validation error',
          'error': 123,
          'error_type': false,
          'path': 456,
        },
      );

      final stackTrace = StackTrace.current;

      final result = DioExceptionMapper.map(original, l10n, stackTrace);

      expect(result.message, 'Validation error');
      expect(result.error, isNull);
      expect(result.errorType, isNull);
      expect(result.path, isNull);
    });
  });
}
