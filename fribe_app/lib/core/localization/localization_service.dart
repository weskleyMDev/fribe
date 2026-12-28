import 'package:fribe_app/core/localization/generated/app_localizations.dart';

/// Provides access to the application's localized strings.
final class LocalizationService {
  /// Creates a localization service with the given localizations.
  new(this.l10n);

  /// The currently active localized strings.
  S l10n;
}
