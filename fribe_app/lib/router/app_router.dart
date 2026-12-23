import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/screens/admin/admin_home.dart';
import 'package:fribe_app/screens/auth/login_screen.dart';
import 'package:fribe_app/screens/splash_screen.dart';
import 'package:fribe_app/screens/user/user_home.dart';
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
        final location = state.matchedLocation;
        final isLoggingIn = location == '/login';

        if (authState is AuthCheckingSession) {
          return location == '/splash' ? null : '/splash';
        }

        if (authState is AuthSessionError) {
          return location == '/splash' ? null : '/splash';
        }

        if (authState is AuthInitial) {
          return location == '/splash' ? null : '/splash';
        }

        if (authState is AuthLoggingOut) {
          return null;
        }

        if (authState is AuthLogoutError) {
          return null;
        }

        if (authState is AuthLoading) {
          return null;
        }

        if (authState is UnauthorizedState) {
          return isLoggingIn ? null : '/login';
        }

        if (authState is AuthenticatedState) {
          final role = authState.user.role.name;

          final isAdmin = role == 'admin';
          final isUser = role == 'user';

          if (isLoggingIn) {
            if (isAdmin) return '/admin';
            if (isUser) return '/user';

            return '/login';
          }

          if (location == '/admin' && !isAdmin) {
            return isUser ? '/user' : '/login';
          }

          if (location == '/user' && !isUser) {
            return isAdmin ? '/admin' : '/login';
          }

          if (location != '/admin' && location != '/user') {
            if (isAdmin) return '/admin';
            if (isUser) return '/user';

            return '/login';
          }
        }

        return null;
      },
      routes: [
        GoRoute(
          path: '/splash',
          name: 'splash',
          builder: (context, state) => SplashScreen(),
        ),
        GoRoute(
          path: '/login',
          name: 'login',
          builder: (context, state) => const LoginScreen(),
        ),
        GoRoute(
          path: '/admin',
          name: 'admin',
          builder: (context, state) => const AdminHomeScreen(),
        ),
        GoRoute(
          path: '/user',
          name: 'user',
          builder: (context, state) => const UserHomeScreen(),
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
