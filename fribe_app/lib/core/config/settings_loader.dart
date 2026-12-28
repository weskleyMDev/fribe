import 'package:flutter_dotenv/flutter_dotenv.dart';
import 'package:fribe_app/core/config/app_settings.dart';

/// Loads application settings from the environment configuration.
final class SettingsLoader {
  /// Loads the environment variables and returns the application settings.
  static Future<AppSettings> load() async {
    await dotenv.load();

    return AppSettings.fromMap(dotenv.env);
  }
}
