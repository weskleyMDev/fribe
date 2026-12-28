import 'package:fribe_app/models/user.dart';
import 'package:fribe_app/services/auth_service.dart';

///
final class AuthRepository {
  ///
  const new({required this._authService});

  final AuthService _authService;

  ///
  Future<User> login({required String email, required String password}) async {
    await _authService.login(email: email, password: password);

    try {
      return await _authService.getMe();
    } on Object {
      await _authService.clearSession();
      rethrow;
    }
  }

  ///
  Future<User> restoreSession() => _authService.getMe();

  ///
  Future<void> logout() => _authService.logout();

  ///
  Future<void> revokeAllSessions() => _authService.revokeAllSessions();
}
