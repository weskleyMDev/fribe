
import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';

import '../core/network/api_client.dart';
import '../core/storage/session_storage.dart';

class AuthService extends ChangeNotifier {
  final ApiClient api;
  final SessionStorage storage;

  bool _sessionInvalidated = false;

  bool get sessionInvalidated => _sessionInvalidated;

  AuthService({
    required this.api,
    required this.storage,
  }) {
    api.onUnauthorized = _handleUnauthorized;
  }

  Future<void> _handleUnauthorized() async {
    _sessionInvalidated = true;
    notifyListeners();
  }

  Future<Map<String, dynamic>> login(
    String email,
    String password,
  ) async {
    final response = await api.dio.post(
      '/api/v1/auth/login',
      data: {
        'username': email,
        'password': password,
      },
      options: Options(
        contentType: Headers.formUrlEncodedContentType,
      ),
    );

    final csrfToken = response.data['csrf_token'] as String;

    await storage.saveCsrfToken(csrfToken);

    final user = await getCurrentUser();

    _sessionInvalidated = false;
    notifyListeners();

    return user;
  }

  Future<Map<String, dynamic>> getCurrentUser() async {
    final response = await api.dio.get(
      '/api/v1/users/me',
    );

    return Map<String, dynamic>.from(response.data);
  }

  Future<Map<String, dynamic>?> restoreSession() async {
    if (!await storage.hasSession()) {
      return null;
    }

    try {
      final user = await getCurrentUser();

      _sessionInvalidated = false;

      return user;
    } on DioException catch (error) {
      if (error.response?.statusCode == 401) {
        // O interceptor já limpou as credenciais.
        return null;
      }

      rethrow;
    }
  }

  Future<void> logout() async {
    await api.dio.post('/api/v1/auth/logout');

    await storage.clear();

    _sessionInvalidated = false;
    notifyListeners();
  }

  @override
  void dispose() {
    api.onUnauthorized = null;
    super.dispose();
  }
}
