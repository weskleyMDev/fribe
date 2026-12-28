// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class SEn extends S {
  SEn([String locale = 'en']) : super(locale);

  @override
  String get appName => 'My application';

  @override
  String welcomeUser(String name) {
    return 'Welcome, $name!';
  }

  @override
  String get products => 'Products';

  @override
  String get settings => 'Settings';
}
