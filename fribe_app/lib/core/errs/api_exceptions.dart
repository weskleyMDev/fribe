/// Represents an exception returned by an API.
final class ApiException implements Exception {
  /// Creates an API exception.
  const new({
    required this.message,
    this.error,
    this.errorType,
    this.statusCode,
    this.path,
  });

  /// The exception message.
  final String message;

  /// The API error name or code.
  final String? error;

  /// The API error type.
  final String? errorType;

  /// The HTTP status code.
  final int? statusCode;

  /// The API request path.
  final String? path;

  @override
  String toString() => message;
}
