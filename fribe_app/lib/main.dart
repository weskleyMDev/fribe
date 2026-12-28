import 'dart:ui';

import 'package:cupertino_ui/cupertino_ui.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_localizations/flutter_localizations.dart'
    hide GlobalMaterialLocalizations, GlobalCupertinoLocalizations;
import 'package:material_ui/material_ui.dart';

import 'blocs/auth/auth_bloc.dart';
import 'core/di/injector.dart';
import 'core/errs/error_handler.dart';
import 'core/localization/generated/app_localizations.dart';
import 'repositories/auth_repository.dart';
import 'router/app_router.dart';
import 'services/auth_service.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();

  FlutterError.onError = (details) {
    ErrorHandler.handle(details.exception, details.stack ?? StackTrace.current);
  };

  PlatformDispatcher.instance.onError = (error, stack) {
    ErrorHandler.handle(error, stack);
    return true;
  };

  final injector = Injector();

  runApp(FribeApp(authService: injector.authService));
}

class FribeApp extends StatefulWidget {
  const FribeApp({super.key, required this.authService});

  final AuthService authService;

  @override
  State<FribeApp> createState() => _FribeAppState();
}

class _FribeAppState extends State<FribeApp> {
  late final AuthRepository _authRepository;
  late final AuthBloc _authBloc;
  late final AppRouter _appRouter;

  @override
  void initState() {
    super.initState();

    _authRepository = AuthRepository(authService: widget.authService);
    _authBloc = AuthBloc(authRepository: _authRepository);
    _appRouter = AppRouter(authBloc: _authBloc);
  }

  @override
  void dispose() {
    _appRouter.dispose();
    _authBloc.close();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return RepositoryProvider.value(
      value: _authRepository,
      child: BlocProvider.value(
        value: _authBloc..add(const AuthSessionCheckRequested()),
        child: MaterialApp.router(
          title: 'Fribe App',
          debugShowCheckedModeBanner: false,
          theme: ThemeData(
            colorScheme: ColorScheme.fromSeed(seedColor: Colors.blue),
            useMaterial3: true,
          ),
          localizationsDelegates: [
            S.delegate,
            GlobalMaterialLocalizations.delegate,
            GlobalWidgetsLocalizations.delegate,
            GlobalCupertinoLocalizations.delegate,
          ],
          supportedLocales: S.supportedLocales,
          routerConfig: _appRouter.router,
        ),
      ),
    );
  }
}
