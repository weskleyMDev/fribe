import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/screens/auth/login_screen.dart';
import 'package:fribe_app/screens/home_screen.dart';
import 'package:go_router/go_router.dart';

final class AppRouter {
  final AuthBloc authBloc;

  late final _AuthBlocRefreshNotifier _refreshNotifier;
  late final GoRouter router;

  AppRouter({required this.authBloc}) {
    _refreshNotifier = _AuthBlocRefreshNotifier(authBloc);
    router = GoRouter(
      initialLocation: '/login',
      refreshListenable: _refreshNotifier,
      redirect: (context, state) {
        final authState = authBloc.state;

        final isAuthenticated = authState is AuthenticatedState;
        final isUnauthorized = authState is UnauthorizedState;
        final isLoggingIn = state.matchedLocation == '/login';

        if (authState is AuthInitial && !isLoggingIn) {
          return '/login';
        }

        if (authState is AuthLoading) {
          return null;
        }

        if (isAuthenticated && isLoggingIn) {
          return '/';
        }

        if (isUnauthorized && !isLoggingIn) {
          return '/login';
        }

        return null;
      },
      routes: [
        GoRoute(
          path: '/',
          name: 'home',
          builder: (context, state) => HomeScreen(),
        ),
        GoRoute(
          path: '/login',
          name: 'login',
          builder: (context, state) => const LoginScreen(),
        ),
      ],
    );
  }

  void dispose() {
    router.dispose();
    _refreshNotifier.dispose();
  }
}

final class _AuthBlocRefreshNotifier extends ChangeNotifier {
  _AuthBlocRefreshNotifier(AuthBloc authBloc) {
    _subscription = authBloc.stream.listen((_) {
      notifyListeners();
    });
  }

  late final StreamSubscription<AuthState> _subscription;

  @override
  void dispose() {
    _subscription.cancel();
    super.dispose();
  }
}
