class ApiException implements Exception {
  final String message;
  final String? error;
  final String? errorType;
  final int? statusCode;
  final String? path;

  const ApiException({
    required this.message,
    this.error,
    this.errorType,
    this.statusCode,
    this.path,
  });

  @override
  String toString() => message;
}
