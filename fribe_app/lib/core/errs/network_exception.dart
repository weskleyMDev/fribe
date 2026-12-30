import 'package:fribe_app/core/errs/app_exception.dart';

/// Represents a network communication failure.
final class NetworkException extends AppException {
  ///
  const new({
    required String message,
    Object? cause,
    StackTrace? stackTrace,
    this.path,
    this.method,
  }) : super(message, cause: cause, stackTrace: stackTrace);

  ///
  final String? path;

  ///
  final String? method;
}
