import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Stores session data securely on the device.
final class SessionStorage {
  /// Creates a session storage using [storage] or the default secure storage.
  new({FlutterSecureStorage? storage})
    : secureStorage = storage ?? const FlutterSecureStorage();

  static const _csrfKey = 'csrf_token';

  /// The secure storage used to persist session data.
  final FlutterSecureStorage secureStorage;

  /// Saves [token] as the CSRF token, or clears it when [token] is empty.
  Future<void> saveCsrfToken(String token) async {
    if (token.isEmpty) {
      await clearCsrfToken();
      return;
    }

    await secureStorage.write(key: _csrfKey, value: token);
  }

  /// Returns the saved CSRF token, if one exists.
  Future<String?> getCsrfToken() => secureStorage.read(key: _csrfKey);

  /// Removes the saved CSRF token.
  Future<void> clearCsrfToken() => secureStorage.delete(key: _csrfKey);

  /// Clears the session's stored data.
  Future<void> clear() => clearCsrfToken();

  /// Whether a non-empty CSRF token is currently stored.
  Future<bool> hasCsrfToken() async {
    final token = await getCsrfToken();

    return token != null && token.isNotEmpty;
  }
}
