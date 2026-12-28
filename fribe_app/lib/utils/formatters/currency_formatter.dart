import 'package:decimal/decimal.dart';
import 'package:intl/intl.dart';

abstract final class CurrencyFormatter {
  static String format(
    Decimal value, {
    required String locale,
    required String currencyCode,
  }) {
    final formatter = NumberFormat.currency(locale: locale, name: currencyCode);

    return formatter.format(value.toDouble());
  }
}
