import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/services/utils_service.dart';

/// Provides HTTP operations for products.
class ProductService {
  /// Creates a [ProductService] backed by the given [_apiClient].
  const new({required this._apiClient});

  final ApiClient _apiClient;

  static const String _prefix = '/products';
  static const String _adminPrefix = '/admin/products';

  /// Retrieves all products.
  Future<List<ProductResponse>> getAll({int skip = 0}) async {
    final response = await _apiClient.get<List<dynamic>>(
      '$_prefix/',
      queryParameters: {'skip': skip},
    );

    final data = validateResponseData(response);

    return parseResponseData<List<dynamic>, List<ProductResponse>>(
      data,
      (items) => items
          .map(
            (json) =>
                ProductResponse.fromMap(Map<String, dynamic>.from(json as Map)),
          )
          .toList(),
    );
  }

  /// Searches products by name with pagination.
  Future<List<ProductResponse>> searchByName({
    required String name,
    int skip = 0,
  }) async {
    final response = await _apiClient.get<List<dynamic>>(
      '$_prefix/search',
      queryParameters: {'name': name, 'skip': skip},
    );

    final data = validateResponseData(response);

    return parseResponseData<List<dynamic>, List<ProductResponse>>(
      data,
      (items) => items
          .map(
            (json) =>
                ProductResponse.fromMap(Map<String, dynamic>.from(json as Map)),
          )
          .toList(),
    );
  }

  /// Retrieves a product by its identifier.
  Future<ProductResponse> getById(int productId) async {
    final response = await _apiClient.get<Map<String, dynamic>>(
      '$_prefix/id/$productId',
    );

    final data = validateResponseData(response);

    return parseResponseData<Map<String, dynamic>, ProductResponse>(
      data,
      ProductResponse.fromMap,
    );
  }

  /// Creates a new product.
  Future<ProductResponse> create(ProductCreate product) async {
    final response = await _apiClient.post<Map<String, dynamic>>(
      '$_adminPrefix/',
      data: product.toMap(),
    );

    final data = validateResponseData(response);

    return parseResponseData<Map<String, dynamic>, ProductResponse>(
      data,
      ProductResponse.fromMap,
    );
  }

  /// Updates an existing product.
  Future<ProductResponse> update({
    required int productId,
    required ProductUpdate product,
  }) async {
    final response = await _apiClient.patch<Map<String, dynamic>>(
      '$_adminPrefix/$productId',
      data: product.toMap(),
    );

    final data = validateResponseData(response);

    return parseResponseData<Map<String, dynamic>, ProductResponse>(
      data,
      ProductResponse.fromMap,
    );
  }

  /// Deletes a product by its identifier.
  Future<void> delete({required int productId}) async {
    await _apiClient.delete<dynamic>('$_adminPrefix/$productId');
  }
}
