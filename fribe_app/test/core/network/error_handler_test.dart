import 'package:flutter/foundation.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/app_exception.dart';
import 'package:fribe_app/core/errs/error_handler.dart';
import 'package:fribe_app/core/errs/network_exception.dart';
import 'package:fribe_app/core/errs/serialization_exception.dart';
import 'package:fribe_app/core/errs/unexpected_exception.dart';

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
    group('AppException', () {
      test('handles generic AppException', () {
        const error = TestAppException('Application error');

        ErrorHandler.handle(error, StackTrace.current);

        expect(logs.any((e) => e.contains('APPLICATION ERROR')), isTrue);

        expect(logs.any((e) => e.contains('Application error')), isTrue);
      });

      test('logs original cause when available', () {
        final cause = Exception('Original cause');

        final error = TestAppExceptionWithCause(
          'Application error',
          cause: cause,
        );

        ErrorHandler.handle(error, StackTrace.current);

        expect(logs.any((e) => e.contains('Original Error: $cause')), isTrue);
      });
    });

    group('ApiException', () {
      test('handles ApiException and logs API metadata', () {
        final cause = Exception('HTTP failure');
        final stackTrace = StackTrace.current;

        final error = ApiException(
          message: 'Not found',
          error: 'RESOURCE_NOT_FOUND',
          errorType: 'NOT_FOUND',
          statusCode: 404,
          path: '/api/users',
          method: 'GET',
          cause: cause,
          stackTrace: stackTrace,
        );

        ErrorHandler.handle(error, stackTrace);

        expect(logs.any((e) => e.contains('API ERROR')), isTrue);

        expect(logs.any((e) => e.contains('Not found')), isTrue);
        expect(logs.any((e) => e.contains('RESOURCE_NOT_FOUND')), isTrue);
        expect(logs.any((e) => e.contains('NOT_FOUND')), isTrue);
        expect(logs.any((e) => e.contains('404')), isTrue);
        expect(logs.any((e) => e.contains('/api/users')), isTrue);
        expect(logs.any((e) => e.contains('GET')), isTrue);
        expect(logs.any((e) => e.contains('Original Error')), isTrue);
      });

      test('handles ApiException without cause or stack trace', () {
        const error = ApiException(
          message: 'Application API error',
          statusCode: 500,
        );

        ErrorHandler.handle(error, StackTrace.current);

        expect(logs.any((e) => e.contains('Application API error')), isTrue);

        expect(logs.any((e) => e.contains('Status Code: 500')), isTrue);

        expect(logs.any((e) => e.contains('Original Error')), isFalse);
      });

      test('handles ApiException with missing metadata', () {
        const error = ApiException(message: 'Server error');

        ErrorHandler.handle(error, StackTrace.current);

        expect(logs.any((e) => e.contains('API ERROR')), isTrue);
        expect(logs.any((e) => e.contains('Server error')), isTrue);
      });
    });

    group('NetworkException', () {
      test('handles NetworkException and logs network metadata', () {
        final cause = Exception('Connection refused');
        final stackTrace = StackTrace.current;

        final error = NetworkException(
          message: 'Unable to connect',
          path: '/api/users',
          method: 'GET',
          cause: cause,
          stackTrace: stackTrace,
        );

        ErrorHandler.handle(error, stackTrace);

        expect(logs.any((e) => e.contains('NETWORK ERROR')), isTrue);
        expect(logs.any((e) => e.contains('Unable to connect')), isTrue);
        expect(logs.any((e) => e.contains('/api/users')), isTrue);
        expect(logs.any((e) => e.contains('GET')), isTrue);
        expect(logs.any((e) => e.contains('Connection refused')), isTrue);
      });

      test('handles NetworkException without cause', () {
        const error = NetworkException(message: 'Connection timeout');

        ErrorHandler.handle(error, StackTrace.current);

        expect(logs.any((e) => e.contains('NETWORK ERROR')), isTrue);
        expect(logs.any((e) => e.contains('Connection timeout')), isTrue);
      });
    });

    group('SerializationException', () {
      test('handles SerializationException and logs original error', () {
        final cause = TypeError();
        final stackTrace = StackTrace.current;

        final error = SerializationException(
          message: 'Response processing failed',
          cause: cause,
          stackTrace: stackTrace,
        );

        ErrorHandler.handle(error, stackTrace);

        expect(logs.any((e) => e.contains('SERIALIZATION ERROR')), isTrue);

        expect(
          logs.any((e) => e.contains('Response processing failed')),
          isTrue,
        );

        expect(logs.any((e) => e.contains('Original Error')), isTrue);

        expect(logs.any((e) => e.contains('TypeError')), isTrue);
      });

      test('handles SerializationException without cause', () {
        const error = SerializationException(message: 'Invalid response');

        ErrorHandler.handle(error, StackTrace.current);

        expect(logs.any((e) => e.contains('SERIALIZATION ERROR')), isTrue);

        expect(logs.any((e) => e.contains('Invalid response')), isTrue);
      });
    });

    group('UnexpectedException', () {
      test('handles UnexpectedException', () {
        final cause = Exception('Unexpected failure');

        final error = UnexpectedException(
          message: 'Unexpected application failure',
          cause: cause,
        );

        ErrorHandler.handle(error, StackTrace.current);

        expect(logs.any((e) => e.contains('APPLICATION ERROR')), isTrue);

        expect(
          logs.any((e) => e.contains('Unexpected application failure')),
          isTrue,
        );

        expect(logs.any((e) => e.contains('Unexpected failure')), isTrue);
      });
    });

    group('Unexpected errors', () {
      test('handles unexpected exceptions', () {
        final error = Exception('Unexpected failure');

        ErrorHandler.handle(error, StackTrace.current);

        expect(logs.any((e) => e.contains('UNEXPECTED ERROR')), isTrue);

        expect(logs.any((e) => e.contains('Unexpected failure')), isTrue);
      });

      test('handles unexpected errors without losing stack trace', () {
        final error = StateError('Unexpected state');
        final stackTrace = StackTrace.fromString('test stack trace');

        ErrorHandler.handle(error, stackTrace);

        expect(logs.any((e) => e.contains('UNEXPECTED ERROR')), isTrue);

        expect(logs.any((e) => e.contains('Unexpected state')), isTrue);

        expect(logs.any((e) => e.contains('test stack trace')), isTrue);
      });
    });
  });
}

final class TestAppExceptionWithCause extends AppException {
  const new(super.message, {super.cause, super.stackTrace});
}
