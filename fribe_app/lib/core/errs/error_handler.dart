import 'package:flutter/foundation.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/app_exception.dart';
import 'package:fribe_app/core/errs/network_exception.dart';
import 'package:fribe_app/core/errs/serialization_exception.dart';

/// Handles application and unexpected errors consistently.
abstract final class ErrorHandler {
  /// Handles [error] and reports it consistently based on its exception type.
  static void handle(Object error, StackTrace stackTrace) {
    if (error is ApiException) {
      _handleApiError(error);
      return;
    }

    if (error is NetworkException) {
      _handleNetworkError(error);
      return;
    }

    if (error is SerializationException) {
      _handleSerializationError(error);
      return;
    }

    if (error is AppException) {
      _handleAppError(error);
      return;
    }

    _handleUnexpectedError(error, stackTrace);
  }

  static void _handleApiError(ApiException error) {
    _header('API ERROR');

    debugPrint('Message: ${error.message}');
    debugPrint('Method: ${error.method}');
    debugPrint('Path: ${error.path}');
    debugPrint('Status Code: ${error.statusCode}');
    debugPrint('API Error: ${error.error}');
    debugPrint('API Error Type: ${error.errorType}');

    _printCause(error.cause, error.stackTrace);
    _footer();
  }

  static void _handleNetworkError(NetworkException error) {
    _header('NETWORK ERROR');

    debugPrint('Message: ${error.message}');
    debugPrint('Method: ${error.method}');
    debugPrint('Path: ${error.path}');

    _printCause(error.cause, error.stackTrace);
    _footer();
  }

  static void _handleSerializationError(SerializationException error) {
    _header('SERIALIZATION ERROR');

    debugPrint('Message: ${error.message}');

    _printCause(error.cause, error.stackTrace);
    _footer();
  }

  static void _handleAppError(AppException error) {
    _header('APPLICATION ERROR');

    debugPrint('Message: ${error.message}');

    _printCause(error.cause, error.stackTrace);
    _footer();
  }

  static void _handleUnexpectedError(Object error, StackTrace stackTrace) {
    _header('UNEXPECTED ERROR');

    debugPrint('Error: $error');
    _printStackTrace(stackTrace);

    _footer();
  }

  static void _printCause(Object? cause, StackTrace? stackTrace) {
    if (cause != null) {
      debugPrint('Original Error: $cause');
    }

    if (stackTrace != null) {
      _printStackTrace(stackTrace);
    }
  }

  static void _header(String title) {
    debugPrint('========== $title ==========');
  }

  static void _footer() {
    debugPrint('================================');
  }

  static void _printStackTrace(StackTrace? stackTrace) {
    if (stackTrace == null) return;

    debugPrint(stackTrace.toString());
  }
}
