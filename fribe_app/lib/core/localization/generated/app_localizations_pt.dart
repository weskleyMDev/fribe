// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Portuguese (`pt`).
final class SPt extends S {
  SPt([String locale = 'pt']) : super(locale);

  @override
  String get appName => 'Fribe';

  @override
  String welcomeUser(String name) {
    return 'Bem-vindo, $name!';
  }

  @override
  String userProfile(String role) {
    return 'Perfil: $role';
  }

  @override
  String get revokeAllSessionsWarning =>
      'Todas as sessões ativas serão encerradas, incluindo esta. Você precisará fazer login novamente.';

  @override
  String get tryAgain => 'Tente novamente';

  @override
  String get unableToConnectServer => 'Não foi possível conectar ao servidor.';

  @override
  String get serverTimeout =>
      'Tempo limite do servidor. Por favor, tente novamente mais tarde.';

  @override
  String get signIn => 'Entrar';

  @override
  String get password => 'Senha';

  @override
  String get exit => 'Sair';

  @override
  String get moreOptions => 'Mais opções';

  @override
  String get revokeAllSessions => 'Revogar Todas as Sessões';

  @override
  String get revokeAll => 'Revogar Todas';

  @override
  String get cancel => 'Cancelar';
}
