import 'package:fribe_app/core/localization/generated/app_localizations.dart';

/// Application-wide localization settings.
abstract final class LocalizationSettings {
  /// The default currency used throughout the application.
  static const String defaultCurrency = 'BRL';

  /// The application localizations for the current locale.
  S get l10n;
}
