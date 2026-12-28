import 'package:flutter/widgets.dart';

/// Provides localization helpers for a [BuildContext].
extension LocaleExtension on BuildContext {
  /// The name of the locale associated with this context.
  String get localeName {
    return Localizations.localeOf(this).toString();
  }
}
