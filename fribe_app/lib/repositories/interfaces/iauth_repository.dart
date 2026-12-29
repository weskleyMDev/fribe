import 'package:fribe_app/models/user.dart';

/// Defines authentication operations for the application.
abstract interface class IAuthRepository {
  /// Logs in a user with the provided credentials.
  Future<User> login({required String email, required String password});

  /// Logs out the current user.
  Future<void> logout();

  /// Restores the authenticated user from an existing session.
  Future<User> restoreSession();

  /// Revokes all sessions associated with the current user.
  Future<void> revokeAllSessions();
}
