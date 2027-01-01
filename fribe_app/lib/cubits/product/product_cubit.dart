import 'dart:async';

import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/core/errs/app_exception.dart';
import 'package:fribe_app/core/errs/error_handler.dart';
import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/repositories/interfaces/iproduct_repository.dart';

part 'product_state.dart';

/// Manages product operations and search pagination.
final class ProductCubit extends Cubit<ProductState> {
  ///
  new({required this._productRepository}) : super(const ProductInitial());

  final IProductRepository _productRepository;

  static const int _pageSize = 10;

  List<ProductResponse> _products = [];

  String? _currentQuery;
  int _currentSkip = 0;

  bool _hasMore = false;
  bool _isLoadingMore = false;

  int _searchRequestId = 0;

  static const Duration _searchDebounceDuration = Duration(milliseconds: 800);

  Timer? _searchDebounce;

  /// Retrieves all products with pagination.
  Future<void> getAll() async {
    _searchDebounce?.cancel();

    final requestId = ++_searchRequestId;

    _currentQuery = null;
    _currentSkip = 0;
    _products = [];
    _hasMore = false;
    _isLoadingMore = false;

    emit(const ProductLoading());

    try {
      final products = await _productRepository.getAll();

      if (requestId != _searchRequestId || isClosed) return;

      _products = products;
      _currentSkip = products.length;
      _hasMore = products.length == _pageSize;

      emit(ProductSuccess(products: _products, hasMore: _hasMore));
    } on AppException catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(ProductFailure(message: error.message));
    } on Object catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(const ProductFailure(message: 'An unexpected error occurred.'));
    }
  }

  /// Searches products by name with debounce.
  Future<void> searchProducts(String name) async {
    _searchDebounce?.cancel();

    final query = name.trim();

    if (query.isEmpty) {
      _currentQuery = null;
      _currentSkip = 0;
      _products = [];
      _hasMore = false;
      _isLoadingMore = false;

      emit(const ProductInitial());
      return;
    }

    final requestId = ++_searchRequestId;

    _currentQuery = query;
    _currentSkip = 0;
    _products = [];
    _hasMore = false;
    _isLoadingMore = false;

    if (query.length < 2) {
      emit(const ProductInitial());
      return;
    }

    emit(const ProductLoading());

    _searchDebounce = Timer(_searchDebounceDuration, () {
      unawaited(_executeSearch(query, requestId));
    });
  }

  /// Loads the next page of products.
  Future<void> loadMore() async {
    final currentState = state;

    if (currentState is! ProductSuccess &&
        currentState is! ProductLoadMoreFailure) {
      return;
    }

    if (!_hasMore || _isLoadingMore) return;

    final requestId = _searchRequestId;
    final query = _currentQuery;
    final skip = _currentSkip;

    _isLoadingMore = true;

    emit(ProductLoadingMore(products: _products));

    try {
      final products = query == null
          ? await _productRepository.getAll(skip: skip)
          : await _productRepository.searchByName(name: query, skip: skip);

      if (requestId != _searchRequestId || isClosed) return;

      _products = [..._products, ...products];
      _currentSkip += products.length;
      _hasMore = products.length == _pageSize;

      emit(ProductSuccess(products: _products, hasMore: _hasMore));
    } on AppException catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(
        ProductLoadMoreFailure(
          products: _products,
          message: error.message,
          hasMore: _hasMore,
        ),
      );
    } on Object catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(
        ProductLoadMoreFailure(
          products: _products,
          message: 'An unexpected error occurred.',
          hasMore: _hasMore,
        ),
      );
    } finally {
      if (requestId == _searchRequestId) {
        _isLoadingMore = false;
      }
    }
  }

  /// Retrieves a product by its identifier.
  Future<void> getById(int productId) async {
    _searchDebounce?.cancel();

    final requestId = ++_searchRequestId;

    _currentQuery = null;
    _currentSkip = 0;
    _products = [];
    _hasMore = false;
    _isLoadingMore = false;

    emit(const ProductLoading());

    try {
      final product = await _productRepository.getById(productId);

      if (requestId != _searchRequestId || isClosed) return;

      emit(ProductDetailSuccess(product: product));
    } on AppException catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(ProductFailure(message: error.message));
    } on Object catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(const ProductFailure(message: 'An unexpected error occurred.'));
    }
  }

  /// Creates a new product.
  Future<void> createProduct(ProductCreate product) async {
    _searchDebounce?.cancel();

    final requestId = ++_searchRequestId;

    _isLoadingMore = false;

    emit(const ProductCreating());

    try {
      final createdProduct = await _productRepository.create(product);

      if (requestId != _searchRequestId || isClosed) return;

      emit(ProductCreated(product: createdProduct));
    } on AppException catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(ProductCreateFailure(message: error.message));
    } on Object catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(
        const ProductCreateFailure(message: 'An unexpected error occurred.'),
      );
    }
  }

  /// Updates an existing product.
  Future<void> updateProduct({
    required int productId,
    required ProductUpdate product,
  }) async {
    _searchDebounce?.cancel();

    final requestId = ++_searchRequestId;

    _isLoadingMore = false;

    emit(const ProductUpdating());

    try {
      final updatedProduct = await _productRepository.update(
        productId: productId,
        product: product,
      );

      if (requestId != _searchRequestId || isClosed) return;

      emit(ProductUpdated(product: updatedProduct));
    } on AppException catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(ProductUpdateFailure(message: error.message));
    } on Object catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(
        const ProductUpdateFailure(message: 'An unexpected error occurred.'),
      );
    }
  }

  /// Deletes an existing product.
  Future<void> deleteProduct(int productId) async {
    _searchDebounce?.cancel();

    final requestId = ++_searchRequestId;

    _isLoadingMore = false;

    emit(ProductDeleting(products: _products));

    try {
      await _productRepository.delete(productId: productId);

      if (requestId != _searchRequestId || isClosed) return;

      _products.removeWhere((product) => product.id == productId);

      if (_currentSkip > 0) {
        _currentSkip--;
      }

      emit(ProductSuccess(products: _products, hasMore: _hasMore));
    } on AppException catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(ProductDeleteFailure(products: _products, message: error.message));
    } on Object catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(
        ProductDeleteFailure(
          products: _products,
          message: 'An unexpected error occurred.',
        ),
      );
    }
  }

  /// Refreshes the current product listing.
  Future<void> refresh() async {
    _searchDebounce?.cancel();
    _searchDebounce = null;

    final query = _currentQuery;

    if (query == null) {
      emit(const ProductInitial());
      return;
    }

    final requestId = ++_searchRequestId;

    _currentSkip = 0;
    _products = [];
    _hasMore = false;
    _isLoadingMore = false;

    if (query.length < 2) {
      emit(const ProductSuccess(products: []));
      return;
    }

    emit(const ProductLoading());

    await _executeSearch(query, requestId);
  }

  ///
  void resetSearch() {
    _searchDebounce?.cancel();
    _searchDebounce = null;

    _searchRequestId++;

    _currentQuery = null;
    _currentSkip = 0;
    _products = [];

    _hasMore = false;
    _isLoadingMore = false;

    emit(const ProductInitial());
  }

  Future<void> _executeSearch(String query, int requestId) async {
    try {
      final products = await _productRepository.searchByName(name: query);

      if (requestId != _searchRequestId || isClosed) return;

      _products = products;
      _currentSkip = products.length;
      _hasMore = products.length == _pageSize;

      emit(ProductSuccess(products: _products, hasMore: _hasMore));
    } on AppException catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(ProductFailure(message: error.message));
    } on Object catch (error, stackTrace) {
      if (requestId != _searchRequestId || isClosed) return;

      ErrorHandler.handle(error, stackTrace);

      emit(const ProductFailure(message: 'An unexpected error occurred.'));
    }
  }

  @override
  Future<void> close() {
    _searchDebounce?.cancel();
    _searchRequestId++;

    return super.close();
  }
}
