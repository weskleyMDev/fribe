part of 'interfaces/icategory_repository.dart';

/// Repository for retrieving category data.
final class CategoryRepository implements ICategoryRepository {
  /// Creates a [CategoryRepository] backed by the given [_categoryService].
  const new({required this._categoryService});

  final CategoryService _categoryService;

  /// Retrieves all categories.
  @override
  Future<List<CategoryResponse>> getAll() => _categoryService.getAll();

  @override
  Future<CategoryResponse> create(CategoryCreate category) =>
      _categoryService.create(category);
}
