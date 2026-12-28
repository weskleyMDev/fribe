import 'package:dio/browser.dart';
import 'package:dio/dio.dart';

/// Configures Dio to use the browser HTTP client with credentials enabled.
void configurePlatformAdapter(Dio dio) {
  dio.httpClientAdapter = BrowserHttpClientAdapter()..withCredentials = true;
}
