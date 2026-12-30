import 'dart:async';
import 'dart:ui';

import 'package:cupertino_ui/cupertino_ui.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_localizations/flutter_localizations.dart'
    hide GlobalCupertinoLocalizations, GlobalMaterialLocalizations;
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/core/config/app_settings.dart';
import 'package:fribe_app/core/config/settings_loader.dart';
import 'package:fribe_app/core/di/injector.dart';
import 'package:fribe_app/core/errs/error_handler.dart';
import 'package:fribe_app/core/localization/generated/app_localizations.dart';
import 'package:fribe_app/core/localization/localization_initializer.dart';
import 'package:fribe_app/cubits/category/category_cubit.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:fribe_app/repositories/auth_repository.dart';
import 'package:fribe_app/repositories/interfaces/icategory_repository.dart';
import 'package:fribe_app/repositories/interfaces/iproduct_repository.dart';
import 'package:fribe_app/router/app_router.dart';
import 'package:material_ui/material_ui.dart';

/// Runtime application settings loaded during startup.
late final AppSettings settings;

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  FlutterError.onError = (details) {
    ErrorHandler.handle(details.exception, details.stack ?? StackTrace.current);
  };

  PlatformDispatcher.instance.onError = (error, stack) {
    ErrorHandler.handle(error, stack);
    return true;
  };

  settings = await SettingsLoader.load();
  final injector = Injector(settings: settings);

  runApp(FribeApp(injector: injector));
}

/// The root widget of the Fribe application.
final class FribeApp extends StatelessWidget {
  /// Creates the root widget with the provided authentication service.
  const new({super.key, required this.injector});

  /// The dependency injector used to provide application services.
  final Injector injector;

  @override
  Widget build(BuildContext context) {
    return MultiRepositoryProvider(
      providers: [
        RepositoryProvider(
          create: (_) => AuthRepository(authService: injector.authService),
        ),
        RepositoryProvider(
          create: (_) =>
              CategoryRepository(categoryService: injector.categoryService),
        ),
        RepositoryProvider(
          create: (_) =>
              ProductRepository(productService: injector.productService),
        ),
      ],
      child: MultiBlocProvider(
        providers: [
          BlocProvider(
            create: (context) =>
                AuthBloc(authRepository: context.read<AuthRepository>())
                  ..add(const AuthSessionCheckRequested()),
          ),
          BlocProvider(
            create: (context) {
              final cubit = CategoryCubit(
                categoryRepository: context.read<CategoryRepository>(),
              );

              unawaited(cubit.getCategories());

              return cubit;
            },
          ),
          BlocProvider(
            create: (context) => ProductCubit(
              productRepository: context.read<ProductRepository>(),
            ),
          ),
        ],
        child: Builder(
          builder: (context) => _AppRouterScope(
            authBloc: context.read<AuthBloc>(),
            injector: injector,
          ),
        ),
      ),
    );
  }
}

final class _AppRouterScope extends StatefulWidget {
  const new({required this.authBloc, required this.injector});

  final AuthBloc authBloc;
  final Injector injector;

  @override
  State<_AppRouterScope> createState() => _AppRouterScopeState();
}

final class _AppRouterScopeState extends State<_AppRouterScope> {
  late final AppRouter _appRouter;

  @override
  void initState() {
    super.initState();
    widget.injector.apiClient.onUnauthorized = () async {
      widget.authBloc.add(const AuthUnauthorizedDetected());
    };
    _appRouter = AppRouter(authBloc: widget.authBloc);
  }

  @override
  void dispose() {
    unawaited(_appRouter.dispose());
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp.router(
      title: 'Fribe',
      debugShowCheckedModeBanner: false,
      theme: ThemeData.dark(useMaterial3: true),
      localizationsDelegates: const [
        S.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      supportedLocales: S.supportedLocales,
      routerConfig: _appRouter.router,
      builder: (context, child) => LocalizationInitializer(
        injector: widget.injector,
        child: child ?? const SizedBox.shrink(),
      ),
    );
  }
}
