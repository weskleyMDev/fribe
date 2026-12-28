import 'base_error.dart';

class LocalizationNotFoundError extends BaseError {
  const LocalizationNotFoundError()
    : super(
        message: 'Localization not found',
        error: 'LOCALIZATION_NOT_FOUND',
        errorType: 'LOCALIZATION_ERROR',
      );
}
