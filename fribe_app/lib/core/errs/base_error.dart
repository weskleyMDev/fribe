abstract class BaseError implements Exception {
  final String message;
  final String error;
  final String errorType;

  const BaseError({
    required this.message,
    required this.error,
    required this.errorType,
  });

  @override
  String toString() => message;
}
