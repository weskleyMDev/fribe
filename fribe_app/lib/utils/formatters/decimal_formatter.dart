import 'package:decimal/decimal.dart';
import 'package:intl/intl.dart';

/// Provides locale-aware formatting for decimal values.
abstract final class DecimalFormatter {
  /// Formats [value] using the provided [locale] and optional [decimalDigits].
  static String format(
    Decimal value, {
    required String locale,
    int? decimalDigits,
  }) {
    final formatter = decimalDigits == null
        ? NumberFormat.decimalPattern(locale)
        : NumberFormat.decimalPatternDigits(
            locale: locale,
            decimalDigits: decimalDigits,
          );

    return formatter.format(value.toDouble());
  }
}
