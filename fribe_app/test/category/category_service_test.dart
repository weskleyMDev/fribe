import 'dart:convert';
import 'dart:typed_data';
import 'dart:ui';

import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:fribe_app/core/config/app_settings.dart';
import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/errs/serialization_exception.dart';
import 'package:fribe_app/core/localization/generated/app_localizations.dart';
import 'package:fribe_app/core/localization/localization_service.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/core/storage/session_storage.dart';
import 'package:fribe_app/models/category/category_create.dart';
import 'package:fribe_app/models/category/category_response.dart';
import 'package:fribe_app/services/category_service.dart';
import 'package:mocktail/mocktail.dart';

class MockFlutterSecureStorage extends Mock implements FlutterSecureStorage;

class MockHttpClientAdapter implements HttpClientAdapter {
  new(this.handler);

  final Future<ResponseBody> Function(RequestOptions options) handler;

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) {
    return handler(options);
  }

  @override
  void close({bool force = false}) {}
}

void main() {
  late CategoryService service;
  late ApiClient apiClient;
  late MockFlutterSecureStorage secureStorage;
  late S l10n;

  final categoriesJson = [
    {'id': 1, 'name': 'Aves'},
    {'id': 2, 'name': 'Bovinos'},
    {'id': 3, 'name': 'Suínos'},
  ];

  ResponseBody response(int statusCode, {Object? data}) {
    return ResponseBody.fromString(
      jsonEncode(data),
      statusCode,
      headers: {
        Headers.contentTypeHeader: ['application/json'],
      },
    );
  }

  Future<void> createClient({
    Future<ResponseBody> Function(RequestOptions options)? handler,
  }) async {
    secureStorage = MockFlutterSecureStorage();

    when(() => secureStorage.read(key: any(named: 'key')))
        .thenAnswer((_) async => null);

    when(() => secureStorage.delete(key: any(named: 'key')))
        .thenAnswer((_) async {});

    when(
      () => secureStorage.write(
        key: any(named: 'key'),
        value: any(named: 'value'),
      ),
    ).thenAnswer((_) async {});

    final storage = SessionStorage(storage: secureStorage);

    apiClient = ApiClient(
      LocalizationService(l10n),
      const AppSettings(
        baseUrl: 'https://api.test.com/api/v1',
        originUrl: 'https://test.com',
        cookieName: 'session',
      ),
      storage: storage,
    );

    apiClient.dio.httpClientAdapter = MockHttpClientAdapter(
      handler ?? (_) async => response(200, data: categoriesJson),
    );

    service = CategoryService(apiClient: apiClient);
  }

  setUpAll(() {
    registerFallbackValue(RequestOptions(path: '/test'));
  });

  setUp(() async {
    TestWidgetsFlutterBinding.ensureInitialized();
    l10n = await S.delegate.load(const Locale('en'));
  });

  group('CategoryService.getAll', () {
    test('returns all categories from API', () async {
      await createClient();

      final result = await service.getAll();

      expect(result, hasLength(3));

      expect(result, [
        const CategoryResponse(id: 1, name: 'Aves'),
        const CategoryResponse(id: 2, name: 'Bovinos'),
        const CategoryResponse(id: 3, name: 'Suínos'),
      ]);
    });

    test('returns an empty list when API has no categories', () async {
      await createClient(handler: (_) async => response(200, data: []));

      final result = await service.getAll();

      expect(result, isEmpty);
    });

    test('sends GET request to correct endpoint', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;

          return response(200, data: categoriesJson);
        },
      );

      await service.getAll();

      expect(capturedRequest?.method, 'GET');
      expect(capturedRequest?.path, '/admin/categories/');
    });

    test('converts JSON list into CategoryResponse objects', () async {
      await createClient(
        handler: (_) async => response(
          200,
          data: [
            {'id': 10, 'name': 'Equinos'},
          ],
        ),
      );

      final result = await service.getAll();

      expect(result.single.id, 10);
      expect(result.single.name, 'Equinos');
      expect(result.single, isA<CategoryResponse>());
    });

    test('throws SerializationException for invalid category data', () async {
      await createClient(
        handler: (_) async => response(
          200,
          data: [
            {'id': 'invalid', 'name': 'Aves'},
          ],
        ),
      );

      await expectLater(
        service.getAll(),
        throwsA(isA<SerializationException>()),
      );
    });

    test(
      'throws SerializationException when category name is missing',
      () async {
        await createClient(
          handler: (_) async => response(
            200,
            data: [
              {'id': 1},
            ],
          ),
        );

        await expectLater(
          service.getAll(),
          throwsA(isA<SerializationException>()),
        );
      },
    );

    test('throws ApiException when API returns HTTP error', () async {
      await createClient(
        handler: (_) async =>
            response(500, data: {'message': 'Internal server error'}),
      );

      await expectLater(
        service.getAll(),
        throwsA(
          isA<ApiException>().having(
            (error) => error.statusCode,
            'statusCode',
            500,
          ),
        ),
      );
    });
  });

  group('CategoryService.create', () {
    test('creates category and returns API response', () async {
      await createClient(
        handler: (_) async =>
            response(201, data: {'id': 10, 'name': 'Equinos'}),
      );

      final result = await service.create(
        const CategoryCreate(name: 'Equinos'),
      );

      expect(result, const CategoryResponse(id: 10, name: 'Equinos'));
    });

    test('sends POST request to correct endpoint', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;

          return response(201, data: {'id': 10, 'name': 'Equinos'});
        },
      );

      await service.create(const CategoryCreate(name: 'Equinos'));

      expect(capturedRequest?.method, 'POST');
      expect(capturedRequest?.path, '/admin/categories/');
    });

    test('sends category name in request body', () async {
      RequestOptions? capturedRequest;

      await createClient(
        handler: (options) async {
          capturedRequest = options;

          return response(201, data: {'id': 10, 'name': 'Equinos'});
        },
      );

      await service.create(const CategoryCreate(name: 'Equinos'));

      expect(capturedRequest?.data, {'name': 'Equinos'});
    });

    test('throws ApiException when creation fails', () async {
      await createClient(
        handler: (_) async => response(
          422,
          data: {
            'message': 'Category already exists',
            'error': 'DUPLICATE_CATEGORY',
            'error_type': 'VALIDATION',
          },
        ),
      );

      await expectLater(
        service.create(const CategoryCreate(name: 'Aves')),
        throwsA(
          isA<ApiException>()
              .having((error) => error.statusCode, 'statusCode', 422)
              .having((error) => error.error, 'error', 'DUPLICATE_CATEGORY'),
        ),
      );
    });

    test('throws SerializationException for invalid response', () async {
      await createClient(
        handler: (_) async =>
            response(201, data: {'id': 'invalid', 'name': 'Equinos'}),
      );

      await expectLater(
        service.create(const CategoryCreate(name: 'Equinos')),
        throwsA(isA<SerializationException>()),
      );
    });
  });
}
