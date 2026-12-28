import 'package:fribe_app/core/errs/base_error.dart';

/// Thrown when the requested localization cannot be found.
final class LocalizationNotFoundError extends BaseError {
  ///
  const new()
    : super(
        message: 'Localization not found',
        error: 'LOCALIZATION_NOT_FOUND',
        errorType: 'LOCALIZATION_ERROR',
      );
}
