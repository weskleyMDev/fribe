part of 'product_form_cubit.dart';

/// Represents the state of the product form.
final class ProductFormState extends Equatable {
  ///
  const new({
    this.name = const ProductName.pure(),
    this.description = const ProductDescription.pure(),
    this.price = const ProductPrice.pure(),
    this.costPrice = const ProductCostPrice.pure(),
    this.minimumQuantity = const ProductMinimumQuantity.pure(),
    this.category = const ProductCategory.pure(),
    this.isEditing = false,
    this.isSubmitting = false,
    this.errorMessage,
    this.savedProduct,
    this.resetKey = 0,
  });

  /// Identifies reset cycles so form widgets can be recreated.
  final int resetKey;

  ///
  final ProductName name;

  ///
  final ProductDescription description;

  ///
  final ProductPrice price;

  ///
  final ProductCostPrice costPrice;

  ///
  final ProductMinimumQuantity minimumQuantity;

  ///
  final ProductCategory category;

  ///
  final bool isEditing;

  ///
  final bool isSubmitting;

  ///
  final String? errorMessage;

  ///
  final ProductResponse? savedProduct;

  /// Whether all required fields are valid.
  bool get isValid => Formz.validate([
    name,
    description,
    price,
    costPrice,
    minimumQuantity,
    if (!isEditing) category,
  ]);

  @override
  List<Object?> get props => [
    resetKey,
    name,
    description,
    price,
    costPrice,
    minimumQuantity,
    category,
    isEditing,
    isSubmitting,
    errorMessage,
    savedProduct,
  ];

  ///
  ProductFormState copyWith({
    int? resetKey,
    ProductName? name,
    ProductDescription? description,
    ProductPrice? price,
    ProductCostPrice? costPrice,
    ProductMinimumQuantity? minimumQuantity,
    ProductCategory? category,
    ProductResponse? savedProduct,
    bool? isEditing,
    bool? isSubmitting,
    String? errorMessage,
    bool clearErrorMessage = false,
    bool clearSavedProduct = false,
  }) {
    return ProductFormState(
      resetKey: resetKey ?? this.resetKey,
      name: name ?? this.name,
      description: description ?? this.description,
      price: price ?? this.price,
      costPrice: costPrice ?? this.costPrice,
      minimumQuantity: minimumQuantity ?? this.minimumQuantity,
      category: category ?? this.category,
      isEditing: isEditing ?? this.isEditing,
      isSubmitting: isSubmitting ?? this.isSubmitting,
      errorMessage: clearErrorMessage
          ? null
          : errorMessage ?? this.errorMessage,
      savedProduct: clearSavedProduct
          ? null
          : savedProduct ?? this.savedProduct,
    );
  }

  /// Converts the form values into a product creation payload.
  ProductCreate toCreate() {
    if (isEditing) {
      throw StateError('Cannot create a product from an editing form.');
    }

    if (!isValid) {
      throw StateError('Cannot create a product with an invalid form.');
    }

    final unitOfMeasure = minimumQuantity.value.unitOfMeasure;

    if (unitOfMeasure == null) {
      throw StateError('Unit of measure must be selected.');
    }

    return ProductCreate(
      name: name.value.trim(),
      description: description.value.trim().isEmpty
          ? null
          : description.value.trim(),
      minimumQuantity: Decimal.parse(minimumQuantity.value.quantity.trim()),
      costPrice: Decimal.parse(costPrice.value.trim()),
      price: Decimal.parse(price.value.trim()),
      categoryId: category.value!,
      unitOfMeasure: unitOfMeasure,
    );
  }

  /// Converts the form values into a product update payload.
  ProductUpdate toUpdate() {
    if (!isEditing) {
      throw StateError('Cannot update a product from a creation form.');
    }

    if (!isValid) {
      throw StateError('Cannot update a product with an invalid form.');
    }

    return ProductUpdate(
      name: name.value.trim(),
      description: description.value.trim(),
      minimumQuantity: Decimal.parse(minimumQuantity.value.quantity.trim()),
      costPrice: Decimal.parse(costPrice.value.trim()),
      price: Decimal.parse(price.value.trim()),
    );
  }
}
