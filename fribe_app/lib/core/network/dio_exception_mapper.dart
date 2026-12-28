import 'package:dio/dio.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';

/// TODO: DOC
class DioExceptionMapper {
  const new _();

  ///
  static ApiException map(DioException exception) {
    final response = exception.response;
    final data = response?.data;

    if (data is Map) {
      final message = data['message'];

      if (message is String && message.trim().isNotEmpty) {
        return ApiException(
          message: message,
          error: data['error'] is String ? data['error'] as String : null,
          errorType: data['error_type'] is String
              ? data['error_type'] as String
              : null,
          statusCode: response?.statusCode,
          path: data['path'] is String ? data['path'] as String : null,
        );
      }
    }

    return ApiException(
      message: _fallbackMessage(exception),
      statusCode: response?.statusCode,
    );
  }

  static String _fallbackMessage(DioException exception) {
    switch (exception.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.sendTimeout:
      case DioExceptionType.receiveTimeout:
      case DioExceptionType.transformTimeout:
        return 'Server timeout. Try again later.';

      case DioExceptionType.connectionError:
        return 'Cannot connect to server.';

      case DioExceptionType.badCertificate:
        return 'Secure connection could not be established.';

      case DioExceptionType.cancel:
        return 'Request was cancelled.';

      case DioExceptionType.badResponse:
        return 'The server returned an unexpected response.';

      case DioExceptionType.unknown:
        return 'An unexpected communication error occurred.';
    }
  }
}
