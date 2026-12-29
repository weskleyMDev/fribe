part of 'category_cubit.dart';

/// Base state for category operations.
sealed class CategoryState extends Equatable {
  const new();

  @override
  List<Object?> get props => [];
}

/// The initial category state.
final class CategoryInitial extends CategoryState {
  ///
  const new();
}

/// The state emitted while category data is loading.
final class CategoryLoading extends CategoryState {
  ///
  const new();
}

/// The state emitted after categories are loaded successfully.
final class CategorySuccess extends CategoryState {
  ///
  const new({required this.categories});

  /// The categories loaded from the API.
  final List<CategoryResponse> categories;

  @override
  List<Object?> get props => [categories];
}

/// The state emitted when category loading fails.
final class CategoryFailure extends CategoryState {
  ///
  const new({required this.message});

  /// The error message describing the category loading failure.
  final String message;

  @override
  List<Object?> get props => [message];
}

/// The state emitted while a category is being created.
final class CategoryCreating extends CategoryState {
  /// Creates a [CategoryCreating] state.
  const new({this.categories = const []});

  /// The categories available while a category is being created.
  final List<CategoryResponse> categories;

  @override
  List<Object?> get props => [categories];
}

/// The state emitted after a category is created successfully.
final class CategoryCreated extends CategoryState {
  /// Creates a [CategoryCreated] state.
  const new({required this.category, required this.categories});

  /// The category created through the API.
  final CategoryResponse category;

  /// The categories available after category creation.
  final List<CategoryResponse> categories;

  @override
  List<Object?> get props => [category, categories];
}

/// The state emitted when category creation fails.
final class CategoryCreateFailure extends CategoryState {
  /// Creates a [CategoryCreateFailure] state.
  const new({required this.message, this.categories = const []});

  /// The error message describing the category creation failure.
  final String message;

  /// The categories available while category creation fails.
  final List<CategoryResponse> categories;

  @override
  List<Object?> get props => [message, categories];
}
