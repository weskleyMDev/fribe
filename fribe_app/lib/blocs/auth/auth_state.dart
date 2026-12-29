part of 'auth_bloc.dart';

/// Base state for authentication and session lifecycle operations.
sealed class AuthState extends Equatable {
  const new();

  /// The authenticated user, or `null` when no user is available.
  User? get user => null;

  @override
  List<Object?> get props => [];
}

/// The initial authentication state.
final class AuthInitial extends AuthState {
  ///
  const new();
}

/// The authentication operation is in progress.
final class AuthLoading extends AuthState {
  ///
  const new();
}

/// The state emitted when a user is authenticated.
final class AuthenticatedState extends AuthState {
  ///
  const new({required this.user});

  @override
  final User user;

  @override
  List<Object?> get props => [user];
}

/// The state emitted when authentication is not authorized.
final class UnauthorizedState extends AuthState {
  ///
  const new({this.message});

  /// An optional message describing the authorization failure.
  final String? message;

  @override
  List<Object?> get props => [message];
}

/// The state emitted when the login operation fails.
final class AuthLoginError extends AuthState {
  ///
  const new({required this.message});

  /// A description of the login failure.
  final String message;

  @override
  List<Object?> get props => [message];
}

/// The state emitted while the authenticated session is being checked.
final class AuthCheckingSession extends AuthState {
  ///
  const new();
}

/// The state emitted when checking the authenticated session fails.
final class AuthSessionError extends AuthState {
  ///
  const new({required this.message});

  /// A description of the session-check failure.
  final String message;

  @override
  List<Object?> get props => [message];
}

/// The state emitted while the authenticated user is logging out.
final class AuthLoggingOut extends AuthState {
  ///
  const new({required this.user});

  @override
  final User user;

  @override
  List<Object?> get props => [user];
}

/// The state emitted when logging out fails.
final class AuthLogoutError extends AuthState {
  ///
  const new({required this.user, required this.message});

  @override
  final User user;

  /// A description of the logout failure.
  final String message;

  @override
  List<Object?> get props => [user, message];
}

/// The state emitted while all authenticated sessions are being revoked.
final class AuthRevokingAllSessions extends AuthState {
  ///
  const new({required this.user});

  @override
  final User user;

  @override
  List<Object?> get props => [user];
}

/// The state emitted when revoking all authenticated sessions fails.
final class AuthRevokeAllSessionsError extends AuthState {
  ///
  const new({required this.user, required this.message});

  @override
  final User user;

  /// A description of the session-revoke failure.
  final String message;

  @override
  List<Object?> get props => [user, message];
}
