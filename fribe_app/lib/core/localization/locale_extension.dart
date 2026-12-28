import 'package:flutter/widgets.dart';

extension LocaleExtension on BuildContext {
  String get localeName {
    return Localizations.localeOf(this).toString();
  }
}
