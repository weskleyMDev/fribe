import 'package:intl/intl.dart';

/// Formats dates and times for a given locale.
abstract final class DateFormatter {
  /// Formats [value] as a localized date.
  static String date(DateTime value, {required String locale}) {
    return DateFormat.yMd(locale).format(value.toLocal());
  }

  /// Formats [value] as a localized time.
  static String time(DateTime value, {required String locale}) {
    return DateFormat.Hm(locale).format(value.toLocal());
  }

  /// Formats [value] as a localized date and time.
  static String dateTime(DateTime value, {required String locale}) {
    return DateFormat.yMd(locale).add_Hm().format(value.toLocal());
  }

  /// Formats [value] as a localized date and time with seconds.
  static String dateTimeWithSeconds(DateTime value, {required String locale}) {
    return DateFormat.yMd(locale).add_Hms().format(value.toLocal());
  }
}
