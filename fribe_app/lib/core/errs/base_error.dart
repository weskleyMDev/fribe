/// Base class for application errors.
abstract class BaseError implements Exception {
  /// Creates a base error with its message and error details.
  const new({
    required this.message,
    required this.error,
    required this.errorType,
  });

  /// A human-readable description of the error.
  final String message;

  /// The underlying error value or identifier.
  final String error;

  /// The category or type of the error.
  final String errorType;

  @override
  String toString() => message;
}
