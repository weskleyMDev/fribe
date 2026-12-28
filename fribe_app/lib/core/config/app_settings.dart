/// Application-wide environment settings.
final class AppSettings {
  /// Creates application settings with the provided values.
  const new({
    required this.baseUrl,
    required this.originUrl,
    required this.cookieName,
  });

  /// Creates application settings from environment variables.
  factory fromMap(Map<String, String> env) {
    String required(String key) {
      final value = env[key];

      if (value == null || value.trim().isEmpty) {
        throw FormatException('Missing environment variable: $key');
      }

      return value.trim();
    }

    return AppSettings(
      baseUrl: required('BASE_URL'),
      originUrl: required('ORIGIN_URL'),
      cookieName: required('COOKIE_NAME'),
    );
  }

  /// The base URL used for application requests.
  final String baseUrl;

  /// The origin URL allowed for application requests.
  final String originUrl;

  /// The name of the authentication cookie.
  final String cookieName;
}
