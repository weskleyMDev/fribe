import 'package:intl/intl.dart';

abstract final class DateFormatter {
  static String date(DateTime value, {required String locale}) {
    return DateFormat.yMd(locale).format(value.toLocal());
  }

  static String time(DateTime value, {required String locale}) {
    return DateFormat.Hm(locale).format(value.toLocal());
  }

  static String dateTime(DateTime value, {required String locale}) {
    return DateFormat.yMd(locale).add_Hm().format(value.toLocal());
  }

  static String dateTimeWithSeconds(DateTime value, {required String locale}) {
    return DateFormat.yMd(locale).add_Hms().format(value.toLocal());
  }
}
