import 'package:bloc_test/bloc_test.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/models/role.dart';
import 'package:fribe_app/models/user.dart';
import 'package:mocktail/mocktail.dart';

import 'auth_login_test.dart';

void main() {
  late MockAuthRepository authRepository;
  late User user;

  setUp(() {
    authRepository = MockAuthRepository();

    user = User(
      id: 1,
      name: 'Test User',
      email: 'user@example.com',
      createdAt: DateTime(2026),
      role: const Role(name: 'admin', description: 'test_role'),
    );
  });

  blocTest<AuthBloc, AuthState>(
    'emits [AuthCheckingSession, AuthenticatedState] '
    'when session restoration succeeds',
    build: () {
      when(authRepository.restoreSession).thenAnswer((_) async => user);

      return AuthBloc(authRepository: authRepository);
    },
    act: (bloc) => bloc.add(const AuthSessionCheckRequested()),
    expect: () => [const AuthCheckingSession(), AuthenticatedState(user: user)],
    verify: (_) {
      verify(authRepository.restoreSession).called(1);
    },
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthCheckingSession, UnauthorizedState] when session returns 401',
    build: () {
      when(() => authRepository.restoreSession()).thenThrow(
        const ApiException(
          message: 'Not authenticated',
          error: 'BASE_ERROR',
          errorType: 'NOT_AUTHENTICATED',
          statusCode: 401,
          path: 'GET /api/v1/users/me',
        ),
      );

      return AuthBloc(authRepository: authRepository);
    },
    act: (bloc) => bloc.add(const AuthSessionCheckRequested()),
    expect: () => [const AuthCheckingSession(), const UnauthorizedState()],
    verify: (_) {
      verify(() => authRepository.restoreSession()).called(1);
    },
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthCheckingSession, AuthSessionError] when session returns 403',
    build: () {
      when(() => authRepository.restoreSession()).thenThrow(
        const ApiException(
          message: 'Permission denied',
          error: 'BASE_ERROR',
          errorType: 'PERMISSION_DENIED',
          statusCode: 403,
          path: 'GET /api/v1/users/me',
        ),
      );

      return AuthBloc(authRepository: authRepository);
    },
    act: (bloc) => bloc.add(const AuthSessionCheckRequested()),
    expect: () => [
      const AuthCheckingSession(),
      const AuthSessionError(message: 'Permission denied'),
    ],
    verify: (_) {
      verify(() => authRepository.restoreSession()).called(1);
    },
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthCheckingSession, AuthSessionError] when session returns 500',
    build: () {
      when(() => authRepository.restoreSession()).thenThrow(
        const ApiException(
          message: 'Internal server error',
          error: 'BASE_ERROR',
          errorType: 'SERVER_ERROR',
          statusCode: 500,
          path: 'GET /api/v1/users/me',
        ),
      );

      return AuthBloc(authRepository: authRepository);
    },
    act: (bloc) => bloc.add(const AuthSessionCheckRequested()),
    expect: () => [
      const AuthCheckingSession(),
      const AuthSessionError(message: 'Internal server error'),
    ],
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthCheckingSession, AuthSessionError] when an AppException occurs',
    build: () {
      when(() => authRepository.restoreSession())
          .thenThrow(const TestAppException('Localization not found'));

      return AuthBloc(authRepository: authRepository);
    },
    act: (bloc) => bloc.add(const AuthSessionCheckRequested()),
    expect: () => [
      const AuthCheckingSession(),
      const AuthSessionError(message: 'Localization not found'),
    ],
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthCheckingSession, AuthSessionError] when an '
    'unexpected error occurs',
    build: () {
      when(() => authRepository.restoreSession())
          .thenThrow(Exception('Unexpected error'));

      return AuthBloc(authRepository: authRepository);
    },
    act: (bloc) => bloc.add(const AuthSessionCheckRequested()),
    expect: () => [
      const AuthCheckingSession(),
      const AuthSessionError(message: 'Unable to verify the current session.'),
    ],
  );
}
