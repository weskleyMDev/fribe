import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class SessionStorage {
  static const _cookieKey = 'session_cookie';
  static const _csrfKey = 'csrf_token';

  final FlutterSecureStorage _storage;

  SessionStorage({FlutterSecureStorage? storage})
    : _storage = storage ?? const FlutterSecureStorage();

  Future<void> saveCookie(String cookie) async {
    if (kIsWeb) return;

    if (cookie.isEmpty) {
      await _storage.delete(key: _cookieKey);
      return;
    }

    await _storage.write(key: _cookieKey, value: cookie);
  }

  Future<String?> getCookie() async {
    if (kIsWeb) return null;

    return _storage.read(key: _cookieKey);
  }

  Future<void> saveCsrfToken(String token) async {
    if (token.isEmpty) {
      await _storage.delete(key: _csrfKey);
      return;
    }

    await _storage.write(key: _csrfKey, value: token);
  }

  Future<String?> getCsrfToken() => _storage.read(key: _csrfKey);

  Future<void> clear() async {
    await _storage.delete(key: _cookieKey);
    await _storage.delete(key: _csrfKey);
  }

  Future<bool> hasSession() async {
    final csrfToken = await getCsrfToken();

    if (csrfToken == null || csrfToken.isEmpty) {
      return false;
    }

    if (kIsWeb) return true;

    final cookie = await getCookie();

    return cookie != null && cookie.isNotEmpty;
  }
}
