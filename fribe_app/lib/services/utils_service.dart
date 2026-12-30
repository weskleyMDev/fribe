import 'package:dio/dio.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/serialization_exception.dart';

/// Validates that a response contains data.
///
/// Throws an [ApiException] when the response data is null.
T validateResponseData<T>(Response<T?> response) {
  final data = response.data;

  if (data == null) {
    throw ApiException(
      message: 'The server returned an empty data response.',
      statusCode: response.statusCode,
    );
  }

  return data;
}

/// Parses response data and converts serialization failures into
/// [SerializationException].
R parseResponseData<T, R>(T data, R Function(T data) parser) {
  try {
    return parser(data);
  } catch (error, stackTrace) {
    final message = error is TypeError
        ? 'The server returned data in an unexpected format.'
        : 'The server returned invalid data.';

    if (error is TypeError ||
        error is FormatException ||
        error is ArgumentError ||
        error is StateError) {
      Error.throwWithStackTrace(
        SerializationException(
          message: message,
          cause: error,
          stackTrace: stackTrace,
        ),
        stackTrace,
      );
    }

    Error.throwWithStackTrace(error, stackTrace);
  }
}
