import 'package:flutter/foundation.dart';
import 'package:fribe_app/core/errs/base_error.dart';

/// Handles application and unexpected errors consistently.
abstract final class ErrorHandler {
  /// Logs an application error or an unexpected error.
  static void handle(Object error, StackTrace stackTrace) {
    if (error is BaseError) {
      _handleAppError(error);
    } else {
      _handleUnexpectedError(error, stackTrace);
    }
  }

  static void _handleAppError(BaseError error) {
    debugPrint('Error: ${error.error}');
    debugPrint('Error Type: ${error.errorType}');
    debugPrint('Message: ${error.message}');
  }

  static void _handleUnexpectedError(Object error, StackTrace stackTrace) {
    debugPrint('Unexpected Error: $error');
    debugPrintStack(stackTrace: stackTrace);
  }
}
