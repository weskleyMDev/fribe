import 'package:bloc_test/bloc_test.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/app_exception.dart';
import 'package:fribe_app/models/role.dart';
import 'package:fribe_app/models/user.dart';
import 'package:fribe_app/repositories/interfaces/iauth_repository.dart';
import 'package:mocktail/mocktail.dart';

class MockAuthRepository extends Mock implements IAuthRepository;

final class TestAppException extends AppException {
  const new(super.message);
}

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
    'emits [AuthLoading, AuthenticatedState] when login succeeds',
    build: () {
      when(
        () => authRepository.login(
          email: 'user@example.com',
          password: 'password123',
        ),
      ).thenAnswer((_) async => user);

      return AuthBloc(authRepository: authRepository);
    },
    act: (bloc) => bloc.add(
      const AuthLoginRequested(
        email: 'user@example.com',
        password: 'password123',
      ),
    ),
    expect: () => [const AuthLoading(), AuthenticatedState(user: user)],
    verify: (_) {
      verify(
        () => authRepository.login(
          email: 'user@example.com',
          password: 'password123',
        ),
      ).called(1);
    },
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthLoading, AuthLoginError] when login fails with 401',
    build: () {
      when(
        () => authRepository.login(
          email: 'user@example.com',
          password: 'wrong-password',
        ),
      ).thenThrow(
        const ApiException(
          message: 'Not authenticated',
          error: 'BASE_ERROR',
          errorType: 'NOT_AUTHENTICATED',
          statusCode: 401,
          path: 'GET /api/v1/auth/login',
        ),
      );

      return AuthBloc(authRepository: authRepository);
    },
    act: (bloc) => bloc.add(
      const AuthLoginRequested(
        email: 'user@example.com',
        password: 'wrong-password',
      ),
    ),
    expect: () => [
      const AuthLoading(),
      const AuthLoginError(message: 'Not authenticated'),
    ],
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthLoading, AuthLoginError] when an unexpected error occurs',
    build: () {
      when(
        () => authRepository.login(
          email: 'user@example.com',
          password: 'password123',
        ),
      ).thenThrow(Exception('Unexpected error'));

      return AuthBloc(authRepository: authRepository);
    },
    act: (bloc) => bloc.add(
      const AuthLoginRequested(
        email: 'user@example.com',
        password: 'password123',
      ),
    ),
    expect: () => [
      const AuthLoading(),
      const AuthLoginError(message: 'An unexpected error occurred.'),
    ],
  );

  blocTest<AuthBloc, AuthState>(
    'emits [AuthLoading, AuthLoginError] when an AppException occurs',
    build: () {
      when(
        () => authRepository.login(
          email: 'user@example.com',
          password: 'password123',
        ),
      ).thenThrow(const TestAppException('Application error'));

      return AuthBloc(authRepository: authRepository);
    },
    act: (bloc) => bloc.add(
      const AuthLoginRequested(
        email: 'user@example.com',
        password: 'password123',
      ),
    ),
    expect: () => [
      const AuthLoading(),
      const AuthLoginError(message: 'Application error'),
    ],
  );
}
