// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
final class SEn extends S {
  SEn([String locale = 'en']) : super(locale);

  @override
  String get appName => 'Fribe';

  @override
  String welcomeUser(String name) {
    return 'Welcome, $name!';
  }

  @override
  String userProfile(String role) {
    return 'Profile: $role';
  }

  @override
  String get revokeAllSessionsWarning =>
      'All active sessions will be terminated, including this one. You will need to log in again.';

  @override
  String get tryAgain => 'Try again';

  @override
  String get unableToConnectServer => 'Unable to connect to the server.';

  @override
  String get serverTimeout => 'Server timeout. Please try again later.';

  @override
  String get signIn => 'Sign In';

  @override
  String get password => 'Password';

  @override
  String get exit => 'Exit';

  @override
  String get moreOptions => 'More Options';

  @override
  String get revokeAllSessions => 'Revoke All Sessions';

  @override
  String get revokeAll => 'Revoke All';

  @override
  String get cancel => 'Cancel';
}
