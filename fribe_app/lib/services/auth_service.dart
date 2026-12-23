import 'package:dio/dio.dart';
import 'package:fribe_app/models/auth/login_response.dart';
import 'package:fribe_app/models/user.dart';

import '../core/network/api_client.dart';
import '../core/storage/session_storage.dart';

final class AuthService {
  static const String _prefix = '/auth/';
  final ApiClient _apiClient;
  final SessionStorage _storage;

  const AuthService({required this._apiClient, required this._storage});

  Future<LoginSuccessResponse> login({
    required String email,
    required String password,
  }) async {
    final response = await _apiClient.dio.post<Map<String, dynamic>>(
      '${_prefix}login',
      data: {'email': email, 'password': password},
      options: Options(
        extra: {'skipCsrf': true, 'skipUnauthorizedHandler': true},
      ),
    );

    final loginResponse = LoginSuccessResponse.fromJson(response.data!);

    await _storage.saveCsrfToken(loginResponse.csrfToken);

    return loginResponse;
  }

  Future<User> getMe() async {
    final response = await _apiClient.dio.get<Map<String, dynamic>>(
      '/users/me',
    );

    return User.fromJson(response.data!);
  }

  Future<void> logout() async {
    await _apiClient.dio.post<void>('${_prefix}logout');
    await _apiClient.clearSession();
  }

  Future<void> revokeAllSessions() async {
    await _apiClient.dio.delete<void>('${_prefix}sessions');
    await _apiClient.clearSession();
  }

  Future<void> clearSession() => _apiClient.clearSession();
}
