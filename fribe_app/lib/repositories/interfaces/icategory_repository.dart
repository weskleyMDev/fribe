import 'package:fribe_app/models/category/category_create.dart';
import 'package:fribe_app/models/category/category_response.dart';
import 'package:fribe_app/services/category_service.dart';

part '../category_repository.dart';

/// Repository interface for retrieving category data.
abstract interface class ICategoryRepository {
  /// Retrieves all categories.
  Future<List<CategoryResponse>> getAll();

  /// Creates a new category.
  Future<CategoryResponse> create(CategoryCreate category);
}
