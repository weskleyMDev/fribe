import 'package:fribe_app/models/auth/login_response.dart';

import '../core/network/api_client.dart';
import '../core/storage/session_storage.dart';

final class AuthService {
  final ApiClient _apiClient;
  final SessionStorage _storage;

  const AuthService({required this._apiClient, required this._storage});

  Future<LoginSuccessResponse> login({
    required String email,
    required String password,
  }) async {
    throw UnimplementedError();
  }
}
