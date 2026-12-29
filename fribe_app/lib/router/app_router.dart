import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/cubits/login/login_cubit.dart';
import 'package:fribe_app/cubits/product/form/cubit/product_form_cubit.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:fribe_app/repositories/interfaces/iproduct_repository.dart';
import 'package:fribe_app/screens/admin/admin_home.dart';
import 'package:fribe_app/screens/auth/login_screen.dart';
import 'package:fribe_app/screens/product/form/product_form_screen.dart';
import 'package:fribe_app/screens/splash_screen.dart';
import 'package:fribe_app/screens/user/user_home.dart';
import 'package:go_router/go_router.dart';

/// Configures the application routes and authentication redirects.
final class AppRouter {
  /// Creates the application router for [authBloc].
  new({required this.authBloc}) {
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
          builder: (context, state) => const SplashScreen(),
        ),
        GoRoute(
          path: '/login',
          name: 'login',
          builder: (context, state) => BlocProvider(
            create: (_) => LoginFormCubit(),
            child: const LoginScreen(),
          ),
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
        GoRoute(
          path: '/products/new',
          name: 'product-create',
          builder: (context, state) => MultiBlocProvider(
            providers: [
              BlocProvider(create: (_) => ProductFormCubit.create()),
              BlocProvider(
                create: (context) => ProductCubit(
                  productRepository: context.read<ProductRepository>(),
                ),
              ),
            ],
            child: const ProductFormScreen(),
          ),
        ),
      ],
    );
  }

  /// The authentication bloc used to guard and refresh routes.
  final AuthBloc authBloc;

  late final _AuthBlocRefreshNotifier _refreshNotifier;

  /// The configured GoRouter used for application navigation.
  late final GoRouter router;

  /// Disposes the router and its authentication refresh listener.
  Future<void> dispose() async {
    router.dispose();
    await _refreshNotifier.close();
  }
}

final class _AuthBlocRefreshNotifier extends ChangeNotifier {
  new(AuthBloc authBloc) {
    _subscription = authBloc.stream.listen((_) {
      notifyListeners();
    });
  }

  late final StreamSubscription<AuthState> _subscription;

  Future<void> close() async {
    await _subscription.cancel();
    super.dispose();
  }
}
