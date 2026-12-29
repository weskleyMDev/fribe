import 'package:fribe_app/core/errs/app_exception.dart';

/// Thrown when the requested localization cannot be found.
final class LocalizationNotFoundError extends AppException {
  ///
  const new() : super('Localization not found');
}
