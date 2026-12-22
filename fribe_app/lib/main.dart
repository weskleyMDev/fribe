import 'package:dio/dio.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/core/storage/session_storage.dart';
import 'package:fribe_app/repositories/auth_repository.dart';
import 'package:fribe_app/services/auth_service.dart';

void main() {
  // runApp(FribeApp());
  testLogin();
}
//
// class FribeApp extends StatelessWidget {
//   const FribeApp({super.key});
//
//   @override
//   Widget build(BuildContext context) {
//     return MaterialApp(
//       title: 'Fribe App',
//       debugShowCheckedModeBanner: false,
//       theme: ThemeData(
//         colorScheme: ColorScheme.fromSeed(seedColor: Colors.blue),
//         useMaterial3: true,
//       ),
//       home: HomeScreen(),
//     );
//   }
// }

final storage = SessionStorage();

final apiClient = ApiClient(storage: storage);

final authService = AuthService(apiClient: apiClient, storage: storage);

final authRepository = AuthRepository(authService: authService);

Future<void> testLogin() async {
  try {
    await authRepository.login(email: '', password: '');

    print('Login realizado!');

    print('CSRF salvo: ${await storage.hasCsrfToken()}');

    final user = await authRepository.getMe();

    print('Usuário autenticado: $user');
  } on DioException catch (error) {
    print('Erro HTTP: ${error.response?.statusCode}');
    print('Resposta: ${error.response?.data}');
  } catch (error) {
    print('Erro inesperado: $error');
  }
}
