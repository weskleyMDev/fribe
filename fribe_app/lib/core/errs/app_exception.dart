/// Base exception type for application-specific errors.
abstract class AppException implements Exception {
  ///
  const new(this.message, {this.cause, this.stackTrace});

  /// Human-readable description of the error.
  final String message;

  /// Original exception that caused this error.
  final Object? cause;

  /// Original stack trace.
  final StackTrace? stackTrace;

  @override
  String toString() => message;
}
