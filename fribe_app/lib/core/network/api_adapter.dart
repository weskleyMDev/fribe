import 'package:dio/dio.dart';
import 'package:fribe_app/core/network/api_adapter_stub.dart'
    if (dart.library.html) 'api_adapter_web.dart'
    as adapter;

/// Configures the Dio client with the platform-specific HTTP adapter.
void configureApiAdapter(Dio dio) {
  adapter.configurePlatformAdapter(dio);
}
