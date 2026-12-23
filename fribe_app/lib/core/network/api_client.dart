import 'package:cookie_jar/cookie_jar.dart';
import 'package:dio/dio.dart';
import 'package:dio_cookie_manager/dio_cookie_manager.dart';
import 'package:flutter/foundation.dart';
import 'package:fribe_app/core/storage/secure_cookie_storage.dart';

import '../storage/session_storage.dart';
import 'api_adapter.dart';

class ApiClient {
  static const String baseUrl = 'http://localhost:8000/api/v1';
  static const String frontendOrigin = 'http://localhost:4580';
  static const String sessionCookieName = 'session_id';

  final SessionStorage storage;

  late final Dio dio;
  late final CookieJar cookieJar;

  Future<void> Function()? onUnauthorized;

  ApiClient({required this.storage}) {
    dio = Dio(
      BaseOptions(
        baseUrl: baseUrl,
        connectTimeout: const Duration(seconds: 15),
        receiveTimeout: const Duration(seconds: 15),
        sendTimeout: kIsWeb ? null : const Duration(seconds: 15),
        headers: {
          'Accept': 'application/json',
          if (!kIsWeb) 'Origin': frontendOrigin,
        },
      ),
    );

    configureApiAdapter(dio);

    _configureCookieJar();
    _configureInterceptors();
  }

  void _configureCookieJar() {
    if (kIsWeb) {
      cookieJar = WebCookieJar();
      return;
    }
    cookieJar = PersistCookieJar(
      persistSession: true,
      ignoreExpires: false,
      storage: SecureCookieStorage(storage: storage.secureStorage),
    );

    dio.interceptors.add(CookieManager(cookieJar));
  }

  void _configureInterceptors() {
    dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          try {
            final method = options.method.toUpperCase();
            final isSafeMethod = ['GET', 'HEAD', 'OPTIONS'].contains(method);
            final skipCsrf = options.extra['skipCsrf'] == true;

            if (!isSafeMethod && !skipCsrf) {
              final csrfToken = await storage.getCsrfToken();

              if (csrfToken != null && csrfToken.isNotEmpty) {
                options.headers['X-CSRF-Token'] = csrfToken;
              }
            }

            handler.next(options);
          } catch (error) {
            handler.reject(DioException(requestOptions: options, error: error));
          }
        },

        onError: (error, handler) async {
          final statusCode = error.response?.statusCode;
          final skipUnauthorized =
              error.requestOptions.extra['skipUnauthorizedHandler'] == true;

          if (statusCode == 401 && !skipUnauthorized) {
            try {
              await clearSession();
              await onUnauthorized?.call();
            } catch (_) {
              // Preserva o erro HTTP original.
            }
          }

          handler.next(error);
        },
      ),
    );
  }

  Future<void> clearSession() async {
    await cookieJar.deleteAll();
    await storage.clear();
  }
}
