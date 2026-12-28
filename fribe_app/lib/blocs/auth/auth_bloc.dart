import 'dart:async';

import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/models/user.dart';
import 'package:fribe_app/repositories/auth_repository.dart';

part 'auth_event.dart';
part 'auth_state.dart';

/// Bloc responsible for authentication
final class AuthBloc extends Bloc<AuthEvent, AuthState> {
  ///
  new({required this._authRepository}) : super(const AuthInitial()) {
    on<AuthLoginRequested>(_authLoginRequested);
    on<AuthLogoutRequested>(_authLogoutRequested);
    on<AuthSessionCheckRequested>(_authSessionCheckRequested);
    on<AuthRevokeAllSessionsRequested>(_authRevokeAllSessionsRequested);
  }

  final AuthRepository _authRepository;

  Future<void> _authLoginRequested(
    AuthLoginRequested event,
    Emitter<AuthState> emit,
  ) async {
    emit(const AuthLoading());

    try {
      final user = await _authRepository.login(
        email: event.email,
        password: event.password,
      );

      emit(AuthenticatedState(user: user));
    } on ApiException catch (err) {
      emit(UnauthorizedState(message: err.message));
    } on Object {
      emit(const UnauthorizedState(message: 'An unexpected error occurred.'));
    }
  }

  Future<void> _authLogoutRequested(
    AuthLogoutRequested event,
    Emitter<AuthState> emit,
  ) async {
    final currentState = state;

    if (currentState is! AuthenticatedState) return;

    final user = currentState.user;

    emit(AuthLoggingOut(user: user));

    try {
      await _authRepository.logout();

      emit(const UnauthorizedState());
    } on ApiException catch (err) {
      if (err.statusCode == 401) {
        emit(const UnauthorizedState());
        return;
      }

      emit(AuthLogoutError(user: user, message: err.message));
    } on Object {
      emit(
        AuthLogoutError(
          user: user,
          message: 'Unable to complete logout. Try again later.',
        ),
      );
    }
  }

  Future<void> _authSessionCheckRequested(
    AuthSessionCheckRequested event,
    Emitter<AuthState> emit,
  ) async {
    emit(const AuthCheckingSession());

    try {
      final user = await _authRepository.restoreSession();

      emit(AuthenticatedState(user: user));
    } on ApiException catch (err) {
      if (err.statusCode == 401) {
        emit(const UnauthorizedState());
        return;
      }
      emit(AuthSessionError(message: err.message));
    } on Object {
      emit(
        const AuthSessionError(
          message: 'Unable to verify the current session.',
        ),
      );
    }
  }

  Future<void> _authRevokeAllSessionsRequested(
    AuthRevokeAllSessionsRequested event,
    Emitter<AuthState> emit,
  ) async {
    final user = switch (state) {
      AuthenticatedState(:final user) => user,
      AuthLogoutError(:final user) => user,
      _ => null,
    };

    if (user == null) return;

    emit(AuthRevokingAllSessions(user: user));

    try {
      await _authRepository.revokeAllSessions();

      emit(const UnauthorizedState());
    } on ApiException catch (err) {
      if (err.statusCode == 401) {
        emit(const UnauthorizedState());
        return;
      }

      emit(AuthRevokeAllSessionsError(user: user, message: err.message));
    } on Object {
      emit(
        AuthRevokeAllSessionsError(
          user: user,
          message: 'Unable to revoke sessions. Try again later.',
        ),
      );
    }
  }
}
