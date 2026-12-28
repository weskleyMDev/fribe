import 'package:flutter/widgets.dart';
import 'package:fribe_app/core/errs/localization.dart';
import 'package:fribe_app/core/localization/generated/app_localizations.dart';

/// Provides convenient access to the application's localized resources.
extension LocalizationExtension on BuildContext {
  /// Returns the localized resources for this context.
  S get l10n {
    final localization = S.of(this);

    if (localization == null) {
      throw const LocalizationNotFoundError();
    }

    return localization;
  }
}
