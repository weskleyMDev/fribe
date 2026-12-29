import 'package:dio/dio.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/localization/generated/app_localizations.dart';

/// Maps Dio exceptions to application API exceptions.
final class DioExceptionMapper {
  /// Prevents instances of [DioExceptionMapper] from being created.
  const new _();

  /// Maps a Dio exception to an application API exception.
  static ApiException map(
    DioException exception,
    S l10n,
    StackTrace? stackTrace,
  ) {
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
          originalException: exception,
          originalStackTrace: stackTrace,
        );
      }
    }

    return ApiException(
      message: _fallbackMessage(exception, l10n),
      statusCode: response?.statusCode,
      path: exception.requestOptions.path,
      originalException: exception,
      originalStackTrace: stackTrace,
    );
  }

  static String _fallbackMessage(DioException exception, S l10n) {
    switch (exception.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.sendTimeout:
      case DioExceptionType.receiveTimeout:
      case DioExceptionType.transformTimeout:
        return l10n.serverTimeout;

      case DioExceptionType.connectionError:
        return l10n.unableToConnectServer;

      case DioExceptionType.badCertificate:
        return 'It was not possible to establish a secure connection.';

      case DioExceptionType.cancel:
        return 'The request has been canceled.';

      case DioExceptionType.badResponse:
        return 'The server returned an unexpected response.';

      case DioExceptionType.unknown:
        return 'An unexpected communication error occurred.';
    }
  }
}
