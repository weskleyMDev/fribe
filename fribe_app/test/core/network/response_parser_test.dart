import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/serialization_exception.dart';
import 'package:fribe_app/models/category/category_response.dart';
import 'package:fribe_app/services/utils_service.dart';

void main() {
  group('validateResponseData', () {
    test('returns response data when it is not null', () {
      final response = Response<String>(
        requestOptions: RequestOptions(path: '/test'),
        statusCode: 200,
        data: 'success',
      );

      final result = validateResponseData(response);

      expect(result, 'success');
    });

    test('returns empty lists without treating them as null', () {
      final response = Response<List<dynamic>>(
        requestOptions: RequestOptions(path: '/test'),
        statusCode: 200,
        data: [],
      );

      final result = validateResponseData(response);

      expect(result, isEmpty);
    });

    test('throws ApiException when response data is null', () {
      final response = Response<String>(
        requestOptions: RequestOptions(path: '/test'),
        statusCode: 204,
      );

      expect(
        () => validateResponseData(response),
        throwsA(
          isA<ApiException>()
              .having((error) => error.statusCode, 'statusCode', 204)
              .having(
                (error) => error.message,
                'message',
                'The server returned an empty data response.',
              ),
        ),
      );
    });
  });

  group('parseResponseData', () {
    test('returns parsed data successfully', () {
      final result = parseResponseData({
        'id': 1,
        'name': 'Aves',
      }, CategoryResponse.fromMap);

      expect(result.id, 1);
      expect(result.name, 'Aves');
    });

    test('converts TypeError into SerializationException', () {
      final result = expectLater(
        () => parseResponseData('invalid', (data) => data as int),
        throwsA(
          isA<SerializationException>()
              .having(
                (error) => error.message,
                'message',
                'The server returned data in an unexpected format.',
              )
              .having((error) => error.cause, 'cause', isA<TypeError>())
              .having((error) => error.stackTrace, 'stackTrace', isNotNull),
        ),
      );

      return result;
    });

    test('converts FormatException into SerializationException', () {
      expect(
        () => parseResponseData('invalid-date', DateTime.parse),
        throwsA(
          isA<SerializationException>()
              .having(
                (error) => error.message,
                'message',
                'The server returned invalid data.',
              )
              .having((error) => error.cause, 'cause', isA<FormatException>())
              .having((error) => error.stackTrace, 'stackTrace', isNotNull),
        ),
      );
    });

    test('converts ArgumentError into SerializationException', () {
      final original = ArgumentError.value('invalid', 'value');

      expect(
        () => parseResponseData('invalid', (_) => throw original),
        throwsA(
          isA<SerializationException>().having(
            (error) => error.cause,
            'cause',
            same(original),
          ),
        ),
      );
    });

    test('converts StateError into SerializationException', () {
      expect(
        () => parseResponseData(<String>[], (data) => data.first),
        throwsA(
          isA<SerializationException>().having(
            (error) => error.cause,
            'cause',
            isA<StateError>(),
          ),
        ),
      );
    });

    test('preserves original exception and stack trace', () {
      Object? originalError;
      StackTrace? originalStackTrace;

      try {
        parseResponseData('invalid', (data) => data as int);
      } on SerializationException catch (error) {
        originalError = error.cause;
        originalStackTrace = error.stackTrace;
      }

      expect(originalError, isA<TypeError>());
      expect(originalStackTrace, isNotNull);
      expect(originalStackTrace.toString(), contains('parseResponseData'));
    });

    test('does not convert unrelated exceptions', () {
      final original = Exception('Unexpected application failure');

      expect(
        () => parseResponseData('value', (_) => throw original),
        throwsA(same(original)),
      );
    });
  });
}
