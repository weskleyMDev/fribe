import 'dart:async';

import 'package:dio/dio.dart';
import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/models/user.dart';
import 'package:fribe_app/repositories/auth_repository.dart';

part 'auth_event.dart';
part 'auth_state.dart';

class AuthBloc extends Bloc<AuthEvent, AuthState> {
  final AuthRepository _authRepository;

  AuthBloc({required this._authRepository}) : super(AuthInitial()) {
    on<AuthLoginRequested>(_authLoginRequested);
    on<AuthLogoutRequested>(_authLogoutRequested);
    on<AuthSessionCheckRequested>(_authSessionCheckRequested);
    on<AuthRevokeAllSessionsRequested>(_authRevokeAllSessionsRequested);
  }

  Future<void> _authLoginRequested(
    AuthLoginRequested event,
    Emitter<AuthState> emit,
  ) async {
    emit(AuthLoading());

    try {
      final user = await _authRepository.login(
        email: event.email,
        password: event.password,
      );

      emit(AuthenticatedState(user: user));
    } on DioException catch (err) {
      emit(UnauthorizedState(message: _mapDioError(err)));
    } catch (_) {
      emit(UnauthorizedState(message: 'An unexpected error occurred.'));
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
    } on DioException catch (err) {
      if (err.response?.statusCode == 401) {
        emit(const UnauthorizedState());
        return;
      }

      emit(AuthLogoutError(user: user, message: _mapDioError(err)));
    } catch (_) {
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
    emit(AuthCheckingSession());

    try {
      final user = await _authRepository.restoreSession();

      emit(AuthenticatedState(user: user));
    } on DioException catch (err) {
      if (err.response?.statusCode == 401) {
        emit(const UnauthorizedState());
        return;
      }
      emit(AuthSessionError(message: _mapDioError(err)));
    } catch (_) {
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
    } on DioException catch (err) {
      if (err.response?.statusCode == 401) {
        emit(const UnauthorizedState());
        return;
      }

      emit(AuthRevokeAllSessionsError(user: user, message: _mapDioError(err)));
    } catch (_) {
      emit(
        AuthRevokeAllSessionsError(
          user: user,
          message: 'Unable to revoke sessions. Try again later.',
        ),
      );
    }
  }

  String _mapDioError(DioException error) {
    switch (error.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.sendTimeout:
      case DioExceptionType.receiveTimeout:
        return 'server timeout. try again later';
      case DioExceptionType.badCertificate:
        throw UnimplementedError();
      case DioExceptionType.badResponse:
        switch (error.response?.statusCode) {
          case 401:
            return 'Invalid email or password';
          case 403:
            return 'Insufficient permissions';
          case 409:
            return 'Maximum number of simultaneous sessions reached';
          case 422:
            return 'Invalid data';
          case 429:
            return 'Too many tries. wait a moment';
          case 500:
          case 502:
          case 503:
          case 504:
            return 'A server error occurred';
          default:
            break;
        }
      case DioExceptionType.cancel:
        throw UnimplementedError();
      case DioExceptionType.connectionError:
        return 'Cannot connect to server';
      case DioExceptionType.unknown:
        throw UnimplementedError();
      case DioExceptionType.transformTimeout:
        throw UnimplementedError();
    }
    return 'Authentication could not be performed.';
  }
}
