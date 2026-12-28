import 'package:cookie_jar/cookie_jar.dart';
import 'package:dio/dio.dart';
import 'package:dio_cookie_manager/dio_cookie_manager.dart';
import 'package:flutter/foundation.dart';
import 'package:fribe_app/core/network/api_adapter.dart';
import 'package:fribe_app/core/network/dio_exception_mapper.dart';
import 'package:fribe_app/core/storage/secure_cookie_storage.dart';
import 'package:fribe_app/core/storage/session_storage.dart';

class ApiClient {
  new({required this.storage}) {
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

  static const String baseUrl = 'http://localhost:8000/api/v1';
  static const String frontendOrigin = 'http://localhost:4580';
  static const String sessionCookieName = 'session_id';

  final SessionStorage storage;

  late final Dio dio;
  late final CookieJar cookieJar;

  Future<void> Function()? onUnauthorized;

  Future<Response<T>> get<T>(
    String path, {
    Map<String, dynamic>? queryParameters,
    Options? options,
  }) {
    return _request(
      () =>
          dio.get<T>(path, queryParameters: queryParameters, options: options),
    );
  }

  Future<Response<T>> post<T>(String path, {Object? data, Options? options}) {
    return _request(() => dio.post<T>(path, data: data, options: options));
  }

  Future<Response<T>> delete<T>(String path, {Options? options}) {
    return _request(() => dio.delete<T>(path, options: options));
  }

  Future<Response<T>> _request<T>(
    Future<Response<T>> Function() request,
  ) async {
    try {
      return await request();
    } on DioException catch (error) {
      throw DioExceptionMapper.map(error);
    }
  }

  void _configureCookieJar() {
    if (kIsWeb) {
      cookieJar = WebCookieJar();
      return;
    }
    cookieJar = PersistCookieJar(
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
