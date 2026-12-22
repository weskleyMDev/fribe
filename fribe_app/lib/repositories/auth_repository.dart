import 'package:fribe_app/models/auth/login_response.dart';
import 'package:fribe_app/services/auth_service.dart';

final class AuthRepository {
  final AuthService _authService;

  const AuthRepository({required this._authService});

  Future<LoginSuccessResponse> login({
    required String email,
    required String password,
  }) => _authService.login(email: email, password: password);

  Future<Map<String, dynamic>> getMe() => _authService.getMe();
}
