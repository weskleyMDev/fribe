import 'package:fribe_app/models/user.dart';
import 'package:fribe_app/services/auth_service.dart';

final class AuthRepository {
  final AuthService _authService;

  const AuthRepository({required this._authService});

  Future<User> login({required String email, required String password}) async {
    await _authService.login(email: email, password: password);

    try {
      return await _authService.getMe();
    } catch (_) {
      await _authService.clearSession();
      rethrow;
    }
  }

  Future<User> restoreSession() async => await _authService.getMe();

  Future<void> logout() async {
    await _authService.logout();
  }

  Future<void> revokeAllSessions() async {
    await _authService.revokeAllSessions();
  }
}
