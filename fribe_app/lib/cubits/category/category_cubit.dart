import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/core/errs/app_exception.dart';
import 'package:fribe_app/core/errs/error_handler.dart';
import 'package:fribe_app/models/category/category_create.dart';
import 'package:fribe_app/models/category/category_response.dart';
import 'package:fribe_app/repositories/interfaces/icategory_repository.dart';

part 'category_state.dart';

/// Manages category loading and creation operations.
class CategoryCubit extends Cubit<CategoryState> {
  /// Creates a [CategoryCubit] with the given category repository.
  new({required this._categoryRepository}) : super(const CategoryInitial());
  final ICategoryRepository _categoryRepository;

  List<CategoryResponse> get _currentCategories => switch (state) {
    CategorySuccess(:final categories) => categories,
    CategoryCreating(:final categories) => categories,
    CategoryCreated(:final categories) => categories,
    CategoryCreateFailure(:final categories) => categories,
    _ => const [],
  };

  /// Loads all categories from the category repository.
  Future<void> getCategories() async {
    emit(const CategoryLoading());

    try {
      final categories = await _categoryRepository.getAll();

      emit(CategorySuccess(categories: categories));
    } on AppException catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      emit(CategoryFailure(message: error.message));
    } on Object catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      emit(const CategoryFailure(message: 'An unexpected error occurred.'));
    }
  }

  /// Creates a category and updates the current category list.
  Future<void> createCategory(CategoryCreate category) async {
    final currentCategories = _currentCategories;

    emit(CategoryCreating(categories: currentCategories));

    try {
      final createdCategory = await _categoryRepository.create(category);

      final updatedCategories = [...currentCategories, createdCategory];

      emit(
        CategoryCreated(
          category: createdCategory,
          categories: updatedCategories,
        ),
      );
    } on AppException catch (error) {
      emit(
        CategoryCreateFailure(
          message: error.message,
          categories: currentCategories,
        ),
      );
    } on Object catch (error, stackTrace) {
      ErrorHandler.handle(error, stackTrace);
      emit(
        CategoryCreateFailure(
          message: 'An unexpected error occurred.',
          categories: currentCategories,
        ),
      );
    }
  }
}
