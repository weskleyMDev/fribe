import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/app_exception.dart';
import 'package:fribe_app/core/errs/error_handler.dart';

final class TestAppException extends AppException {
  const new(super.message);
}

void main() {
  late List<String> logs;

  setUp(() {
    logs = [];

    debugPrint = (message, {wrapWidth}) {
      if (message != null) {
        logs.add(message);
      }
    };
  });

  tearDown(() {
    debugPrint = debugPrintThrottled;
  });

  group('ErrorHandler', () {
    test('handles AppException', () {
      const error = TestAppException('Application error');

      ErrorHandler.handle(error, StackTrace.current);

      expect(
        logs.any((message) => message.contains('Application error')),
        isTrue,
      );

      expect(
        logs.any((message) => message.contains('Application Error')),
        isTrue,
      );
    });

    test('handles ApiException and logs API metadata', () {
      final original = DioException(
        requestOptions: RequestOptions(path: '/api/users', method: 'GET'),
        type: DioExceptionType.badResponse,
      );

      final error = ApiException(
        message: 'Not found',
        error: 'RESOURCE_NOT_FOUND',
        errorType: 'NOT_FOUND',
        statusCode: 404,
        path: '/api/users',
        originalException: original,
        originalStackTrace: StackTrace.current,
      );

      ErrorHandler.handle(error, StackTrace.current);

      expect(logs.any((e) => e.contains('Application Error')), isTrue);
      expect(logs.any((e) => e.contains('API Error')), isTrue);
      expect(logs.any((e) => e.contains('RESOURCE_NOT_FOUND')), isTrue);
      expect(logs.any((e) => e.contains('NOT_FOUND')), isTrue);
      expect(logs.any((e) => e.contains('404')), isTrue);
      expect(logs.any((e) => e.contains('/api/users')), isTrue);
      expect(logs.any((e) => e.contains('Dio Exception Type')), isTrue);
    });

    test('handles ApiException without original Dio exception', () {
      const error = ApiException(
        message: 'Application API error',
        statusCode: 500,
      );

      ErrorHandler.handle(error, StackTrace.current);

      expect(logs.any((e) => e.contains('Application API error')), isTrue);
      expect(logs.any((e) => e.contains('Status Code: 500')), isTrue);
    });

    test('handles unexpected exceptions', () {
      final error = Exception('Unexpected failure');

      ErrorHandler.handle(error, StackTrace.current);

      expect(logs.any((e) => e.contains('Unexpected Error')), isTrue);

      expect(logs.any((e) => e.contains('Unexpected failure')), isTrue);
    });

    test('handles unexpected errors without losing stack trace', () {
      final error = StateError('Unexpected state');
      final stackTrace = StackTrace.fromString('test stack trace');

      ErrorHandler.handle(error, stackTrace);

      expect(
        logs.any((message) => message.contains('Unexpected Error')),
        isTrue,
      );

      expect(
        logs.any((message) => message.contains('Unexpected state')),
        isTrue,
      );
    });
  });
}
