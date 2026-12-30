import 'package:fribe_app/core/errs/app_exception.dart';

/// Represents an error while processing or converting data.
final class SerializationException extends AppException {
  ///
  const new({required String message, Object? cause, StackTrace? stackTrace})
    : super(message, cause: cause, stackTrace: stackTrace);
}
