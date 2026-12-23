part of 'auth_bloc.dart';

sealed class AuthState extends Equatable {
  const AuthState();

  User? get user => null;

  @override
  List<Object?> get props => [];
}

final class AuthInitial extends AuthState {
  const AuthInitial();
}

final class AuthLoading extends AuthState {
  const AuthLoading();
}

final class AuthenticatedState extends AuthState {
  @override
  final User user;

  const AuthenticatedState({required this.user});

  @override
  List<Object?> get props => [user];
}

final class UnauthorizedState extends AuthState {
  final String? message;

  const UnauthorizedState({this.message});

  @override
  List<Object?> get props => [message];
}

final class AuthCheckingSession extends AuthState {
  const AuthCheckingSession();
}

final class AuthSessionError extends AuthState {
  final String message;

  const AuthSessionError({required this.message});

  @override
  List<Object?> get props => [message];
}

final class AuthLoggingOut extends AuthState {
  @override
  final User user;

  const AuthLoggingOut({required this.user});

  @override
  List<Object?> get props => [user];
}

final class AuthLogoutError extends AuthState {
  @override
  final User user;

  final String message;

  const AuthLogoutError({required this.user, required this.message});

  @override
  List<Object?> get props => [user, message];
}

final class AuthRevokingAllSessions extends AuthState {
  @override
  final User user;

  const AuthRevokingAllSessions({required this.user});

  @override
  List<Object?> get props => [user];
}

final class AuthRevokeAllSessionsError extends AuthState {
  @override
  final User user;

  final String message;

  const AuthRevokeAllSessionsError({required this.user, required this.message});

  @override
  List<Object?> get props => [user, message];
}
