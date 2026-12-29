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
    'emits [AuthRevokingAllSessions, UnauthorizedState] when revocation '
    'succeeds',
    build: () {
      when(() => authRepository.revokeAllSessions()).thenAnswer((_) async {});

      return AuthBloc(authRepository: authRepository);
    },
    seed: () => AuthenticatedState(user: user),
    act: (bloc) => bloc.add(const AuthRevokeAllSessionsRequested()),
    expect: () => [
      AuthRevokingAllSessions(user: user),
      const UnauthorizedState(),
    ],
    verify: (_) {
      verify(() => authRepository.revokeAllSessions()).called(1);
    },
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthRevokingAllSessions, UnauthorizedState] when revocation '
    'returns 401',
    build: () {
      when(() => authRepository.revokeAllSessions()).thenThrow(
        const ApiException(
          message: 'Not authenticated',
          error: 'BASE_ERROR',
          errorType: 'NOT_AUTHENTICATED',
          statusCode: 401,
          path: 'DELETE /api/v1/auth/sessions',
        ),
      );

      return AuthBloc(authRepository: authRepository);
    },
    seed: () => AuthenticatedState(user: user),
    act: (bloc) => bloc.add(const AuthRevokeAllSessionsRequested()),
    expect: () => [
      AuthRevokingAllSessions(user: user),
      const UnauthorizedState(),
    ],
    verify: (_) {
      verify(() => authRepository.revokeAllSessions()).called(1);
    },
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthRevokingAllSessions, AuthRevokeAllSessionsError] when '
    ' revocation returns 403',
    build: () {
      when(() => authRepository.revokeAllSessions()).thenThrow(
        const ApiException(
          message: 'Permission denied',
          error: 'BASE_ERROR',
          errorType: 'PERMISSION_DENIED',
          statusCode: 403,
          path: 'DELETE /api/v1/auth/sessions',
        ),
      );

      return AuthBloc(authRepository: authRepository);
    },
    seed: () => AuthenticatedState(user: user),
    act: (bloc) => bloc.add(const AuthRevokeAllSessionsRequested()),
    expect: () => [
      AuthRevokingAllSessions(user: user),
      AuthRevokeAllSessionsError(user: user, message: 'Permission denied'),
    ],
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthRevokingAllSessions, AuthRevokeAllSessionsError] when '
    'revocation returns 500',
    build: () {
      when(() => authRepository.revokeAllSessions()).thenThrow(
        const ApiException(
          message: 'Internal server error',
          error: 'BASE_ERROR',
          errorType: 'SERVER_ERROR',
          statusCode: 500,
          path: 'DELETE /api/v1/auth/sessions',
        ),
      );

      return AuthBloc(authRepository: authRepository);
    },
    seed: () => AuthenticatedState(user: user),
    act: (bloc) => bloc.add(const AuthRevokeAllSessionsRequested()),
    expect: () => [
      AuthRevokingAllSessions(user: user),
      AuthRevokeAllSessionsError(user: user, message: 'Internal server error'),
    ],
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthRevokingAllSessions, AuthRevokeAllSessionsError] when an '
    'AppException occurs',
    build: () {
      when(() => authRepository.revokeAllSessions())
          .thenThrow(const TestAppException('Application error'));

      return AuthBloc(authRepository: authRepository);
    },
    seed: () => AuthenticatedState(user: user),
    act: (bloc) => bloc.add(const AuthRevokeAllSessionsRequested()),
    expect: () => [
      AuthRevokingAllSessions(user: user),
      AuthRevokeAllSessionsError(user: user, message: 'Application error'),
    ],
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthRevokingAllSessions, AuthRevokeAllSessionsError] when an '
    'unexpected error occurs',
    build: () {
      when(() => authRepository.revokeAllSessions())
          .thenThrow(Exception('Unexpected error'));

      return AuthBloc(authRepository: authRepository);
    },
    seed: () => AuthenticatedState(user: user),
    act: (bloc) => bloc.add(const AuthRevokeAllSessionsRequested()),
    expect: () => [
      AuthRevokingAllSessions(user: user),
      AuthRevokeAllSessionsError(
        user: user,
        message: 'Unable to revoke sessions. Try again later.',
      ),
    ],
  );
}
