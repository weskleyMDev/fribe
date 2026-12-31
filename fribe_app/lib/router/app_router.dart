import 'dart:async';

import 'package:flutter/widgets.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/cubits/login/login_cubit.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/repositories/interfaces/iproduct_repository.dart';
import 'package:fribe_app/screens/admin/admin_home.dart';
import 'package:fribe_app/screens/auth/login_screen.dart';
import 'package:fribe_app/screens/product/form/product_form_screen.dart';
import 'package:fribe_app/screens/product/product_screen.dart';
import 'package:fribe_app/screens/splash_screen.dart';
import 'package:fribe_app/screens/user/user_home.dart';
import 'package:go_router/go_router.dart';

/// Configures the application routes and authentication redirects.
final class AppRouter {
  /// Creates the application router for [authBloc].
  new({required this.authBloc}) {
    _refreshNotifier = _AuthBlocRefreshNotifier(authBloc);
    final rootNavigatorKey = GlobalKey<NavigatorState>();
    router = GoRouter(
      initialLocation: '/login',
      navigatorKey: rootNavigatorKey,
      refreshListenable: _refreshNotifier,
      redirect: (context, state) {
        final authState = authBloc.state;
        final location = state.matchedLocation;

        final isLoggingIn = location == '/login';
        final isSplash = location == '/splash';

        if (authState is AuthCheckingSession ||
            authState is AuthSessionError ||
            authState is AuthInitial) {
          return isSplash ? null : '/splash';
        }

        if (authState is AuthLoggingOut ||
            authState is AuthLogoutError ||
            authState is AuthLoading) {
          return null;
        }

        if (authState is UnauthorizedState) {
          return isLoggingIn ? null : '/login';
        }

        if (authState is AuthenticatedState) {
          final role = authState.user.role.name;

          final isAdmin = role == 'admin';
          final isUser = role == 'user';

          // Usuário autenticado não deve permanecer no login ou splash.
          if (isLoggingIn || isSplash) {
            if (isAdmin) return '/admin';
            if (isUser) return '/user';

            return '/login';
          }

          // Identificação das rotas administrativas.
          final isAdminRoute =
              location == '/admin' ||
              location == '/products' ||
              location.startsWith('/products/');

          // Proteção das rotas administrativas.
          if (isAdminRoute && !isAdmin) {
            return isUser ? '/user' : '/login';
          }

          // Proteção da rota do usuário.
          if (location == '/user' && !isUser) {
            return isAdmin ? '/admin' : '/login';
          }

          // Evita que usuários autenticados acessem rotas desconhecidas.
          if (!isAdminRoute && location != '/user') {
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
        ShellRoute(
          builder: (context, state, child) {
            return BlocProvider(
              create: (context) => ProductCubit(
                productRepository: context.read<ProductRepository>(),
              ),
              child: child,
            );
          },
          routes: [
            GoRoute(
              path: '/products',
              name: 'products',
              builder: (context, state) => const ProductsPage(),
              routes: [
                GoRoute(
                  path: 'new',
                  name: 'product-create',
                  builder: (context, state) => const ProductFormScreen(),
                ),
                GoRoute(
                  path: 'edit',
                  name: 'product-edit',
                  builder: (context, state) {
                    final product = state.extra! as ProductResponse;

                    return ProductFormScreen(product: product);
                  },
                ),
              ],
            ),
          ],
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
