import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/core/storage/session_storage.dart';
import 'package:fribe_app/repositories/auth_repository.dart';
import 'package:fribe_app/screens/auth/login_screen.dart';
import 'package:fribe_app/services/auth_service.dart';
import 'package:material_ui/material_ui.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();

  final storage = SessionStorage();
  final apiClient = ApiClient(storage: storage);
  final authService = AuthService(apiClient: apiClient, storage: storage);

  runApp(FribeApp(authService: authService));
}

class FribeApp extends StatelessWidget {
  const FribeApp({super.key, required this.authService});

  final AuthService authService;

  @override
  Widget build(BuildContext context) {
    return RepositoryProvider(
      create: (_) => AuthRepository(authService: authService),
      child: BlocProvider(
        create: (context) =>
            AuthBloc(authRepository: context.read<AuthRepository>()),
        child: MaterialApp(
          title: 'Fribe App',
          debugShowCheckedModeBanner: false,
          theme: ThemeData(
            colorScheme: ColorScheme.fromSeed(seedColor: Colors.blue),
            useMaterial3: true,
          ),
          home: LoginScreen(),
        ),
      ),
    );
  }
}

class HomeScreen extends StatelessWidget {
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: BlocBuilder<AuthBloc, AuthState>(
        builder: (context, state) {
          switch (state) {
            case AuthInitial():
            case AuthLoading():
              return CircularProgressIndicator();
            case AuthenticatedState():
              return Column(
                children: [
                  Center(child: Text(state.user.name)),
                  Center(child: Text(state.user.email)),
                  Center(child: Text(state.user.role.name)),
                ],
              );
            case UnauthorizedState():
              return Center(child: Text(state.message ?? 'Unauthorized'));
          }
        },
      ),
    );
  }
}
