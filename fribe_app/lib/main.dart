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
import 'package:fribe_app/repositories/auth_repository.dart';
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
final class FribeApp extends StatefulWidget {
  /// Creates the root widget with the provided authentication service.
  const new({super.key, required this.injector});

  /// The dependency injector used to provide application services.
  final Injector injector;

  @override
  State<FribeApp> createState() => _FribeAppState();
}

final class _FribeAppState extends State<FribeApp> {
  late final AuthRepository _authRepository;
  late final AuthBloc _authBloc;
  late final AppRouter _appRouter;

  @override
  void initState() {
    super.initState();

    _authRepository = AuthRepository(authService: widget.injector.authService);
    _authBloc = AuthBloc(authRepository: _authRepository);
    _appRouter = AppRouter(authBloc: _authBloc);
  }

  @override
  void dispose() {
    unawaited(_disposeDependencies());
    super.dispose();
  }

  Future<void> _disposeDependencies() async {
    await _appRouter.dispose();
    await _authBloc.close();
  }

  @override
  Widget build(BuildContext context) {
    return RepositoryProvider.value(
      value: _authRepository,
      child: BlocProvider.value(
        value: _authBloc..add(const AuthSessionCheckRequested()),
        child: MaterialApp.router(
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
        ),
      ),
    );
  }
}
