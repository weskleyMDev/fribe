import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';

import '../storage/session_storage.dart';
import 'api_adapter.dart';

class ApiClient {
  static const String baseUrl = 'http://localhost:8000/api/v1';

  // Utilizado somente nas plataformas nativas.
  static const String frontendOrigin = 'http://localhost:4580';

  final SessionStorage storage;
  final String sessionCookieName;

  late final Dio dio;

  Future<void> Function()? onUnauthorized;

  ApiClient({required this.storage, required this.sessionCookieName}) {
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
            // Cookie de sessão nas plataformas nativas.
            if (!kIsWeb) {
              final cookie = await storage.getCookie();

              if (cookie != null && cookie.isNotEmpty) {
                options.headers['Cookie'] = cookie;
              }
            }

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

        onResponse: (response, handler) async {
          try {
            if (!kIsWeb) {
              final cookies = response.headers['set-cookie'];

              if (cookies != null) {
                for (final setCookie in cookies) {
                  final cookiePair = setCookie.split(';').first.trim();

                  if (cookiePair.startsWith('$sessionCookieName=')) {
                    final value = cookiePair.substring(
                      sessionCookieName.length + 1,
                    );
                    await storage.saveCookie(value.isEmpty ? '' : cookiePair);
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
          final skipUnauthorized =
              error.requestOptions.extra['skipUnauthorizedHandler'] == true;

          if (statusCode == 401 && !skipUnauthorized) {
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
