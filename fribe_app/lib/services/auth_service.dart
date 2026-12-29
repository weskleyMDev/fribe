import 'package:dio/dio.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/core/storage/session_storage.dart';
import 'package:fribe_app/models/auth/login_response.dart';
import 'package:fribe_app/models/user.dart';

/// Handles authentication and session management.
final class AuthService {
  ///
  const new({required this._apiClient, required this._storage});

  static const String _prefix = '/auth/';
  final ApiClient _apiClient;
  final SessionStorage _storage;

  /// Logs in a user with [email] and [password].
  Future<LoginSuccessResponse> login({
    required String email,
    required String password,
  }) async {
    _apiClient.resetSessionInvalidation();
    
    final response = await _apiClient.post<Map<String, dynamic>>(
      '${_prefix}login',
      data: {'email': email, 'password': password},
      options: Options(
        extra: {'skipCsrf': true, 'skipUnauthorizedHandler': true},
      ),
    );

    final data = response.data;

    if (data == null) {
      throw ApiException(
        message: 'The server returned an empty login response.',
        statusCode: response.statusCode,
      );
    }

    final loginResponse = LoginSuccessResponse.fromJson(data);

    try {
      await _storage.saveCsrfToken(loginResponse.csrfToken);
    } on Object {
      try {
        await _apiClient.clearSession();
      } on Object {
        // Preserve the original storage exception.
      }

      rethrow;
    }

    return loginResponse;
  }

  /// Returns the currently authenticated user.
  Future<User> getMe() async {
    final response = await _apiClient.get<Map<String, dynamic>>('/users/me');

    final data = response.data;

    if (data == null) {
      throw ApiException(
        message: 'The server returned an empty user response.',
        statusCode: response.statusCode,
      );
    }

    return User.fromJson(data);
  }

  /// Logs out the currently authenticated user.
  Future<void> logout() async {
    await _apiClient.post<void>('${_prefix}logout');
    await _apiClient.clearSession();
  }

  /// Revokes all active sessions for the user.
  Future<void> revokeAllSessions() async {
    await _apiClient.delete<void>('${_prefix}sessions');
    await _apiClient.clearSession();
  }

  /// Clears the currently stored authentication session.
  Future<void> clearSession() => _apiClient.clearSession();
}
