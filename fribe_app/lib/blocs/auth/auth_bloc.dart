import 'dart:async';

import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/app_exception.dart';
import 'package:fribe_app/core/errs/error_handler.dart';
import 'package:fribe_app/models/user.dart';
import 'package:fribe_app/repositories/interfaces/iauth_repository.dart';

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
    on<AuthUnauthorizedDetected>(_authUnauthorizedDetected);
  }

  final IAuthRepository _authRepository;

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
    } on AppException catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      emit(AuthLoginError(message: error.message));
    } on Object catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      emit(const AuthLoginError(message: 'An unexpected error occurred.'));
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
    } on ApiException catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      if (error.statusCode == 401) {
        emit(const UnauthorizedState());
        return;
      }

      emit(AuthLogoutError(user: user, message: error.message));
    } on AppException catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      emit(AuthLogoutError(user: user, message: error.message));
    } on Object catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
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
    } on ApiException catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      if (error.statusCode == 401) {
        emit(const UnauthorizedState());
        return;
      }
      emit(AuthSessionError(message: error.message));
    } on AppException catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      emit(AuthSessionError(message: error.message));
    } on Object catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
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
      AuthRevokeAllSessionsError(:final user) => user,
      _ => null,
    };

    if (user == null) return;

    emit(AuthRevokingAllSessions(user: user));

    try {
      await _authRepository.revokeAllSessions();

      emit(const UnauthorizedState());
    } on ApiException catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      if (error.statusCode == 401) {
        emit(const UnauthorizedState());
        return;
      }

      emit(AuthRevokeAllSessionsError(user: user, message: error.message));
    } on AppException catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      emit(AuthRevokeAllSessionsError(user: user, message: error.message));
    } on Object catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      emit(
        AuthRevokeAllSessionsError(
          user: user,
          message: 'Unable to revoke sessions. Try again later.',
        ),
      );
    }
  }

  void _authUnauthorizedDetected(
    AuthUnauthorizedDetected event,
    Emitter<AuthState> emit,
  ) {
    emit(const UnauthorizedState());
  }
}
