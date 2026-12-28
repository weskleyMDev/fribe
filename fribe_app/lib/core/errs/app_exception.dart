/// Base exception type for application-specific errors.
abstract class AppException implements Exception {
  /// Creates an application exception with the given [message].
  const new(this.message);

  /// The human-readable description of the error.
  final String message;

  @override
  String toString() => message;
}
