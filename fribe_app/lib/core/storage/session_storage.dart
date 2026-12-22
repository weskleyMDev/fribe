import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class SessionStorage {
  static const _csrfKey = 'csrf_token';

  final FlutterSecureStorage secureStorage;

  SessionStorage({FlutterSecureStorage? storage})
    : secureStorage = storage ?? const FlutterSecureStorage();

  Future<void> saveCsrfToken(String token) async {
    if (token.isEmpty) {
      await clearCsrfToken();
      return;
    }

    await secureStorage.write(key: _csrfKey, value: token);
  }

  Future<String?> getCsrfToken() => secureStorage.read(key: _csrfKey);

  Future<void> clearCsrfToken() => secureStorage.delete(key: _csrfKey);

  Future<void> clear() => clearCsrfToken();

  Future<bool> hasCsrfToken() async {
    final token = await getCsrfToken();

    return token != null && token.isNotEmpty;
  }
}
