part of 'interfaces/iproduct_repository.dart';

/// Repository for retrieving and managing product data.
final class ProductRepository implements IProductRepository {
  /// Creates a [ProductRepository] backed by the given [_productService].
  const new({required this._productService});

  final ProductService _productService;

  /// Retrieves all products with pagination.
  @override
  Future<List<ProductResponse>> getAll({int skip = 0}) =>
      _productService.getAll(skip: skip);

  /// Searches products by name with pagination.
  @override
  Future<List<ProductResponse>> searchByName({
    required String name,
    int skip = 0,
  }) => _productService.searchByName(name: name, skip: skip);

  /// Retrieves a product by its identifier.
  @override
  Future<ProductResponse> getById(int productId) =>
      _productService.getById(productId);

  /// Creates a new product.
  @override
  Future<ProductResponse> create(ProductCreate product) =>
      _productService.create(product);

  /// Updates an existing product.
  @override
  Future<ProductResponse> update({
    required int productId,
    required ProductUpdate product,
  }) => _productService.update(productId: productId, product: product);

  @override
  Future<void> delete({required int productId}) =>
      _productService.delete(productId: productId);
}
