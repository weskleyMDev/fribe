
import 'package:dio/dio.dart';

import 'api_adapter_stub.dart'
    if (dart.library.html) 'api_adapter_web.dart';

void configureApiAdapter(Dio dio) {
  configurePlatformAdapter(dio);
}
