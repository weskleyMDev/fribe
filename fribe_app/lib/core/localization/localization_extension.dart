import 'package:flutter/widgets.dart';

import '../errs/localization.dart';
import 'generated/app_localizations.dart';

extension LocalizationExtension on BuildContext {
  S get l10n {
    final localization = S.of(this);

    if (localization == null) {
      throw LocalizationNotFoundError();
    }

    return localization;
  }
}
