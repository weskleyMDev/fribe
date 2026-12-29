import 'package:flutter/foundation.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/app_exception.dart';

/// Handles application and unexpected errors consistently.
abstract final class ErrorHandler {
  /// Logs an application error or an unexpected error.
  static void handle(Object error, StackTrace stackTrace) {
    if (error is AppException) {
      _handleAppError(error, stackTrace);
    } else {
      _handleUnexpectedError(error, stackTrace);
    }
  }

  static void _handleAppError(AppException error, StackTrace stackTrace) {
    debugPrint('Application Error: ${error.message}');

    if (error is ApiException) {
      debugPrint('API Error: ${error.error}');
      debugPrint('API Error Type: ${error.errorType}');
      debugPrint('Status Code: ${error.statusCode}');
      debugPrint('Path: ${error.path}');

      final original = error.originalException;

      if (original != null) {
        debugPrint('Dio Exception Type: ${original.type}');
        debugPrint('Dio Error: ${original.error}');
      }

      if (error.originalStackTrace != null) {
        debugPrintStack(stackTrace: error.originalStackTrace);
        return;
      }
    }

    debugPrintStack(stackTrace: stackTrace);
  }

  static void _handleUnexpectedError(Object error, StackTrace stackTrace) {
    debugPrint('Unexpected Error: $error');
    debugPrintStack(stackTrace: stackTrace);
  }
}
