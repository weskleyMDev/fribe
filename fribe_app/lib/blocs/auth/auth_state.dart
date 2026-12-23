part of 'auth_bloc.dart';

sealed class AuthState extends Equatable {
  const AuthState();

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
