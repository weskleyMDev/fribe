part of 'product_cubit.dart';

/// Base state for product operations.
sealed class ProductState extends Equatable {
  const new();

  @override
  List<Object?> get props => [];
}

/// The initial product state.
final class ProductInitial extends ProductState {
  ///
  const new();
}

/// The state emitted while products are loading.
final class ProductLoading extends ProductState {
  ///
  const new();
}

/// The state emitted after products are loaded successfully.
final class ProductSuccess extends ProductState {
  ///
  const new({required this.products, this.hasMore = false});

  /// The products loaded from the API.
  final List<ProductResponse> products;

  /// Whether more products are available.
  final bool hasMore;

  @override
  List<Object?> get props => [products, hasMore];
}

/// The state emitted when product loading fails.
final class ProductFailure extends ProductState {
  ///
  const new({required this.message});

  /// The error message describing the failure.
  final String message;

  @override
  List<Object?> get props => [message];
}

/// The state emitted while loading more products.
final class ProductLoadingMore extends ProductState {
  ///
  const new({required this.products});

  /// The products already loaded.
  final List<ProductResponse> products;

  @override
  List<Object?> get props => [products];
}

/// The state emitted while creating a product.
final class ProductCreating extends ProductState {
  ///
  const new();
}

/// The state emitted after a product is created successfully.
final class ProductCreated extends ProductState {
  ///
  const new({required this.product});

  /// The created product.
  final ProductResponse product;

  @override
  List<Object?> get props => [product];
}

/// The state emitted when product creation fails.
final class ProductCreateFailure extends ProductState {
  ///
  const new({required this.message});

  /// The error message describing the failure.
  final String message;

  @override
  List<Object?> get props => [message];
}

/// The state emitted while updating a product.
final class ProductUpdating extends ProductState {
  ///
  const new();
}

/// The state emitted after a product is updated successfully.
final class ProductUpdated extends ProductState {
  ///
  const new({required this.product});

  /// The updated product.
  final ProductResponse product;

  @override
  List<Object?> get props => [product];
}

/// The state emitted when product update fails.
final class ProductUpdateFailure extends ProductState {
  ///
  const new({required this.message});

  /// The error message describing the failure.
  final String message;

  @override
  List<Object?> get props => [message];
}

/// The state emitted after a product is loaded by its identifier.
final class ProductDetailSuccess extends ProductState {
  ///
  const new({required this.product});

  /// The product loaded from the API.
  final ProductResponse product;

  @override
  List<Object?> get props => [product];
}

/// The state emitted when loading more products fails.
final class ProductLoadMoreFailure extends ProductState {
  ///
  const new({
    required this.products,
    required this.message,
    required this.hasMore,
  });

  /// The products already loaded before the failure.
  final List<ProductResponse> products;

  /// The error message describing the failure.
  final String message;

  /// Whether more products are available.
  final bool hasMore;

  @override
  List<Object?> get props => [products, message, hasMore];
}

/// The state emitted while a product is being deleted.
final class ProductDeleting extends ProductState {
  ///
  const new({required this.products});

  /// The products already loaded.
  final List<ProductResponse> products;

  @override
  List<Object?> get props => [products];
}

/// The state emitted after a product is deleted successfully.
final class ProductDeleted extends ProductState {
  ///
  const new();
}

/// The state emitted when product deletion fails.
final class ProductDeleteFailure extends ProductState {
  ///
  const new({required this.products, required this.message});

  /// The products already loaded before the failure.
  final List<ProductResponse> products;

  /// The error message describing the failure.
  final String message;

  @override
  List<Object?> get props => [products, message];
}
