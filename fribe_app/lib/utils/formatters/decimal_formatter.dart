import 'package:decimal/decimal.dart';
import 'package:intl/intl.dart';

abstract final class DecimalFormatter {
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
