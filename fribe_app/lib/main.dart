import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/core/storage/session_storage.dart';
import 'package:fribe_app/repositories/auth_repository.dart';
import 'package:fribe_app/router/app_router.dart';
import 'package:fribe_app/services/auth_service.dart';
import 'package:material_ui/material_ui.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();

  final storage = SessionStorage();
  final apiClient = ApiClient(storage: storage);
  final authService = AuthService(apiClient: apiClient, storage: storage);

  runApp(FribeApp(authService: authService));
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
          routerConfig: _appRouter.router,
        ),
      ),
    );
  }
}
