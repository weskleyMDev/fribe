// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Portuguese (`pt`).
class SPt extends S {
  SPt([String locale = 'pt']) : super(locale);

  @override
  String get appName => 'Meu aplicativo';

  @override
  String welcomeUser(String name) {
    return 'Bem-vindo, $name!';
  }

  @override
  String get products => 'Produtos';

  @override
  String get settings => 'Configurações';
}
