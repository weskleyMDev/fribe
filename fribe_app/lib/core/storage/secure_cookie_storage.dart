import 'package:cookie_jar/cookie_jar.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Stores `CookieJar` persistence data using Flutter secure storage.
final class SecureCookieStorage extends Storage {
  /// Creates a secure storage-backed cookie storage.
  const new({required this.storage});

  static const _prefix = 'cookie_jar_';

  /// The secure storage instance used to persist cookie data.
  final FlutterSecureStorage storage;

  String _key(String key) => '$_prefix$key';

  @override
  Future<void> init(bool persistSession, bool ignoreExpires) async {}

  @override
  Future<void> write(String key, String value) =>
      storage.write(key: _key(key), value: value);

  @override
  Future<String?> read(String key) => storage.read(key: _key(key));

  @override
  Future<void> delete(String key) => storage.delete(key: _key(key));

  @override
  Future<void> deleteAll(List<String> keys) async {
    await Future.wait(keys.map(delete));
  }
}
