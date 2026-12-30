import 'package:dio/dio.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/app_exception.dart';
import 'package:fribe_app/core/errs/network_exception.dart';
import 'package:fribe_app/core/errs/serialization_exception.dart';
import 'package:fribe_app/core/errs/unexpected_exception.dart';
import 'package:fribe_app/core/localization/generated/app_localizations.dart';

/// Maps Dio exceptions to application exceptions.
final class DioExceptionMapper {
  const new _();

  /// Maps a Dio exception to the corresponding application exception.
  static AppException map(
    DioException exception,
    S l10n,
    StackTrace stackTrace,
  ) {
    final response = exception.response;
    final request = exception.requestOptions;

    final message = _extractApiMessage(response?.data);

    switch (exception.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.sendTimeout:
      case DioExceptionType.receiveTimeout:
      case DioExceptionType.transformTimeout:
        return NetworkException(
          message: l10n.serverTimeout,
          path: request.path,
          method: request.method,
          cause: exception,
          stackTrace: stackTrace,
        );

      case DioExceptionType.connectionError:
        return NetworkException(
          message: l10n.unableToConnectServer,
          path: request.path,
          method: request.method,
          cause: exception,
          stackTrace: stackTrace,
        );

      case DioExceptionType.badCertificate:
        return NetworkException(
          message: 'It was not possible to establish a secure connection.',
          path: request.path,
          method: request.method,
          cause: exception,
          stackTrace: stackTrace,
        );

      case DioExceptionType.cancel:
        return UnexpectedException(
          message: 'The request has been canceled.',
          cause: exception,
          stackTrace: stackTrace,
        );

      case DioExceptionType.badResponse:
        return ApiException(
          message: message ?? 'The server returned an unexpected response.',
          error: _extractString(response?.data, 'error'),
          errorType: _extractString(response?.data, 'error_type'),
          statusCode: response?.statusCode,
          path: request.path,
          method: request.method,
          cause: exception,
          stackTrace: stackTrace,
        );

      case DioExceptionType.unknown:
        return _mapUnknown(exception, stackTrace);
    }
  }

  static AppException _mapUnknown(
    DioException exception,
    StackTrace stackTrace,
  ) {
    final cause = exception.error;

    if (cause is TypeError || cause is FormatException) {
      return SerializationException(
        message: 'An error occurred while processing the server response.',
        cause: cause,
        stackTrace: stackTrace,
      );
    }

    return UnexpectedException(
      message: 'An unexpected error occurred.',
      cause: cause ?? exception,
      stackTrace: stackTrace,
    );
  }

  static String? _extractApiMessage(Object? data) {
    return _extractString(data, 'message');
  }

  static String? _extractString(Object? data, String key) {
    if (data is! Map) return null;

    final value = data[key];

    if (value is String && value.trim().isNotEmpty) {
      return value;
    }

    return null;
  }
}
