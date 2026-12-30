import 'package:fribe_app/core/errs/app_exception.dart';

/// Represents an unexpected application error.
final class UnexpectedException extends AppException {
  ///
  const new({required String message, Object? cause, StackTrace? stackTrace})
    : super(message, cause: cause, stackTrace: stackTrace);
}
