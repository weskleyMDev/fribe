
import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';

import 'api_adapter.dart';
import 'session_storage.dart';

class ApiClient {
  static const String baseUrl = 'http://localhost:8000';

  // Utilizado somente nas plataformas nativas.
  static const String frontendOrigin = 'http://localhost:3000';

  final SessionStorage storage;

  late final Dio dio;

  Future<void> Function()? onUnauthorized;

  ApiClient(this.storage) {
    dio = Dio(
      BaseOptions(
        baseUrl: baseUrl,
        connectTimeout: const Duration(seconds: 15),
        receiveTimeout: const Duration(seconds: 15),
        sendTimeout: const Duration(seconds: 15),
        headers: {
          'Accept': 'application/json',
          if (!kIsWeb) 'Origin': frontendOrigin,
        },
      ),
    );

    configureApiAdapter(dio);

    dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          try {
            // Windows: envia o cookie manualmente.
            // Web: o navegador envia automaticamente.
            if (!kIsWeb) {
              final cookie = await storage.getCookie();

              if (cookie != null && cookie.isNotEmpty) {
                options.headers['Cookie'] = cookie;
              }
            }

            final method = options.method.toUpperCase();

            if (!['GET', 'HEAD', 'OPTIONS'].contains(method)) {
              final csrfToken = await storage.getCsrfToken();

              if (csrfToken != null && csrfToken.isNotEmpty) {
                options.headers['X-CSRF-Token'] = csrfToken;
              }
            }

            handler.next(options);
          } catch (error) {
            handler.reject(
              DioException(
                requestOptions: options,
                error: error,
              ),
            );
          }
        },

        onResponse: (response, handler) async {
          try {
            // O navegador gerencia o cookie HttpOnly.
            // Nas plataformas nativas, capturamos Set-Cookie.
            if (!kIsWeb) {
              final cookies = response.headers['set-cookie'];

              if (cookies != null) {
                for (final setCookie in cookies) {
                  final cookiePair =
                      setCookie.split(';').first.trim();

                  if (cookiePair.isNotEmpty &&
                      cookiePair.contains('=')) {
                    await storage.saveCookie(cookiePair);
                    break;
                  }
                }
              }
            }

            handler.next(response);
          } catch (error) {
            handler.reject(
              DioException(
                requestOptions: response.requestOptions,
                response: response,
                error: error,
              ),
            );
          }
        },

        onError: (error, handler) async {
          final statusCode = error.response?.statusCode;
          final path = error.requestOptions.path;

          final isLoginRequest = path.endsWith('/auth/login');

          if (statusCode == 401 && !isLoginRequest) {
            try {
              await storage.clear();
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
}
