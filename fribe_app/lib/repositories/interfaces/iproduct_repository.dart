import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/services/product_service.dart';

part '../product_repository.dart';

/// Defines the contract for product data operations.
abstract interface class IProductRepository {
  /// Retrieves all products with pagination.
  Future<List<ProductResponse>> getAll({int skip = 0});

  /// Searches products by name with pagination.
  Future<List<ProductResponse>> searchByName({
    required String name,
    int skip = 0,
  });

  /// Retrieves a product by its identifier.
  Future<ProductResponse> getById(int productId);

  /// Creates a new product.
  Future<ProductResponse> create(ProductCreate product);

  /// Updates an existing product.
  Future<ProductResponse> update({
    required int productId,
    required ProductUpdate product,
  });

  /// Deletes a product by its identifier.
  Future<void> delete({required int productId});
}
