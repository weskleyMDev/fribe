import 'package:decimal/decimal.dart';
import 'package:intl/intl.dart';

/// Formats decimal currency values using locale-specific conventions.
abstract final class CurrencyFormatter {
  /// Formats [value] as currency with the specified [locale] and
  /// [currencyCode].
  static String format(
    Decimal value, {
    required String locale,
    required String currencyCode,
  }) {
    final formatter = NumberFormat.simpleCurrency(
      locale: locale,
      name: currencyCode,
    );

    return formatter.format(value.toDouble());
  }
}
