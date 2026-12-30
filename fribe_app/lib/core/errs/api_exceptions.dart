import 'package:fribe_app/core/errs/app_exception.dart';

/// Represents an error returned by the API.
final class ApiException extends AppException {
  ///
  const new({
    required String message,
    Object? cause,
    StackTrace? stackTrace,
    this.error,
    this.errorType,
    this.statusCode,
    this.path,
    this.method,
  }) : super(message, cause: cause, stackTrace: stackTrace);

  ///
  final String? error;

  ///
  final String? errorType;

  ///
  final int? statusCode;

  ///
  final String? path;

  ///
  final String? method;
}
