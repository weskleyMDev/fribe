part of 'auth_bloc.dart';

/// Events responsible for authentication
sealed class AuthEvent extends Equatable {
  const new();

  @override
  List<Object?> get props => [];
}

/// Login event
final class AuthLoginRequested extends AuthEvent {
  ///
  const new({required this.email, required this.password});

  /// The email address used to request authentication.
  final String email;

  /// The password used to request authentication.
  final String password;

  @override
  List<Object?> get props => [email, password];
}

/// Logout event
final class AuthLogoutRequested extends AuthEvent {
  ///
  const new();
}

/// Session check event
final class AuthSessionCheckRequested extends AuthEvent {
  ///
  const new();
}

/// Revoke all sessions event
final class AuthRevokeAllSessionsRequested extends AuthEvent {
  ///
  const new();
}

/// Event emitted when the API detects an unauthorized session.
final class AuthUnauthorizedDetected extends AuthEvent {
  ///
  const new();
}
