import 'package:dio/dio.dart';
import 'package:fribe_app/core/errs/app_exception.dart';

/// Represents an exception returned by an API.
final class ApiException extends AppException {
  /// Creates an API exception.
  const new({
    required String message,
    this.error,
    this.errorType,
    this.statusCode,
    this.path,
    this.originalException,
    this.originalStackTrace,
  }) : super(message);

  /// The API error name or code.
  final String? error;

  /// The API error type.
  final String? errorType;

  /// The HTTP status code.
  final int? statusCode;

  /// The API request path.
  final String? path;

  /// The original Dio exception, when available.
  final DioException? originalException;

  /// The original stack trace, when available.
  final StackTrace? originalStackTrace;
}
