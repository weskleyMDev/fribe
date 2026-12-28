import 'package:fribe_app/models/user.dart';
import 'package:fribe_app/services/auth_service.dart';

/// Repository that manages authentication and the current user session.
final class AuthRepository {
  /// Creates an authentication repository using the given auth service.
  const new({required this._authService});

  final AuthService _authService;

  /// Logs in with [email] and [password] and returns the authenticated user.
  Future<User> login({required String email, required String password}) async {
    await _authService.login(email: email, password: password);

    try {
      return await _authService.getMe();
    } on Object {
      await _authService.clearSession();
      rethrow;
    }
  }

  /// Restores the current session and returns the authenticated user.
  Future<User> restoreSession() => _authService.getMe();

  /// Logs out the current user.
  Future<void> logout() => _authService.logout();

  /// Revokes every active session for the current user.
  Future<void> revokeAllSessions() => _authService.revokeAllSessions();
}
