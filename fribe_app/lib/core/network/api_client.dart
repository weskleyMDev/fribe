import 'package:cookie_jar/cookie_jar.dart';
import 'package:dio/dio.dart';
import 'package:dio_cookie_manager/dio_cookie_manager.dart';
import 'package:flutter/foundation.dart';
import 'package:fribe_app/core/config/app_settings.dart';
import 'package:fribe_app/core/localization/localization_service.dart';
import 'package:fribe_app/core/network/api_adapter.dart';
import 'package:fribe_app/core/network/dio_exception_mapper.dart';
import 'package:fribe_app/core/storage/secure_cookie_storage.dart';
import 'package:fribe_app/core/storage/session_storage.dart';

/// Provides HTTP access to the application's API and manages session cookies.
final class ApiClient {
  ///
  new(this.localizationService, this.settings, {required this.storage}) {
    dio = Dio(
      BaseOptions(
        baseUrl: baseUrl,
        connectTimeout: const Duration(seconds: 15),
        receiveTimeout: const Duration(seconds: 15),
        sendTimeout: kIsWeb ? null : const Duration(seconds: 15),
        headers: {
          'Accept': 'application/json',
          if (!kIsWeb) 'Origin': originUrl,
        },
      ),
    );

    configureApiAdapter(dio);

    _configureCookieJar();
    _configureInterceptors();
  }

  Future<void>? _unauthorizedFuture;
  bool _sessionInvalidated = false;

  /// The localization service used to translate API errors.
  final LocalizationService localizationService;

  /// The application settings used to configure API requests.
  final AppSettings settings;

  /// The base URL for the application's API.
  String get baseUrl => settings.baseUrl;

  /// The origin URL used for cross-origin requests.
  String get originUrl => settings.originUrl;

  /// The name of the session cookie used by the application.
  String get sessionCookieName => settings.cookieName;

  /// The storage used to persist session and CSRF data.
  final SessionStorage storage;

  /// The Dio HTTP client used to make API requests.
  late final Dio dio;

  /// The cookie jar used to store and manage session cookies.
  late final CookieJar cookieJar;

  /// Called after an unauthorized response clears the local session.
  Future<void> Function()? onUnauthorized;

  /// Sends an HTTP GET request to [path] with optional query parameters and
  /// options.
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

  /// Sends an HTTP POST request to [path] with optional request [data] and
  /// [options].
  Future<Response<T>> post<T>(String path, {Object? data, Options? options}) {
    return _request(() => dio.post<T>(path, data: data, options: options));
  }

  /// Sends an HTTP PATCH request to [path] with optional request [data]
  /// and [options].
  Future<Response<T>> patch<T>(
    String path, {
    Object? data,
    Map<String, dynamic>? queryParameters,
    Options? options,
  }) {
    return _request(
      () => dio.patch<T>(
        path,
        data: data,
        queryParameters: queryParameters,
        options: options,
      ),
    );
  }

  /// Sends an HTTP DELETE request to [path] with optional [options].
  Future<Response<T>> delete<T>(String path, {Options? options}) {
    return _request(() => dio.delete<T>(path, options: options));
  }

  Future<Response<T>> _request<T>(
    Future<Response<T>> Function() request,
  ) async {
    try {
      return await request();
    } on DioException catch (error, stackTrace) {
      final mapped = DioExceptionMapper.map(
        error,
        localizationService.l10n,
        stackTrace,
      );

      Error.throwWithStackTrace(mapped, stackTrace);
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
          } on Object catch (error) {
            handler.reject(DioException(requestOptions: options, error: error));
          }
        },

        onError: (error, handler) async {
          final statusCode = error.response?.statusCode;
          final skipUnauthorized =
              error.requestOptions.extra['skipUnauthorizedHandler'] == true;

          if (statusCode == 401 && !skipUnauthorized) {
            await _invalidateSessionOnce();
          }

          handler.next(error);
        },
      ),
    );
  }

  Future<void> _invalidateSessionOnce() {
    if (_sessionInvalidated) {
      return _unauthorizedFuture ?? Future<void>.value();
    }

    //Immediately blocks new invalidations.
    _sessionInvalidated = true;

    late final Future<void> future;

    future = _performUnauthorized().whenComplete(() {
      if (identical(_unauthorizedFuture, future)) {
        _unauthorizedFuture = null;
      }
    });

    _unauthorizedFuture = future;

    return future;
  }

  Future<void> _performUnauthorized() async {
    try {
      await clearSession();
    } on Object {
      // It does not replace the original HTTP exception.
    }

    try {
      await onUnauthorized?.call();
    } on Object {
      // It does not replace the original HTTP exception.
    }
  }

  /// Clears the session cookies and stored session data.
  Future<void> clearSession() async {
    await Future.wait([cookieJar.deleteAll(), storage.clear()]);
  }

  /// Resets the session invalidation state for a new login.
  void resetSessionInvalidation() {
    _sessionInvalidated = false;
  }
}
