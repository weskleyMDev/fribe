import 'package:dio/dio.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';

/// Validates that a response contains data and returns it.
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
