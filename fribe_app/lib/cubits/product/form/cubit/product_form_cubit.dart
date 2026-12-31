import 'package:decimal/decimal.dart';
import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:formz/formz.dart';
import 'package:fribe_app/cubits/product/form/validators/product_validators.dart';
import 'package:fribe_app/models/product/product_create.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/models/product/product_update.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';

part 'product_form_state.dart';

/// Manages product form values and validation.
final class ProductFormCubit extends Cubit<ProductFormState> {
  /// Creates a form for a new product.
  new create() : super(const ProductFormState());

  /// Creates a form for editing an existing product.
  new edit({required ProductResponse product})
    : super(
        ProductFormState(
          name: ProductName.dirty(product.name),
          description: ProductDescription.dirty(product.description ?? ''),
          price: ProductPrice.dirty(product.price.toString()),
          costPrice: ProductCostPrice.dirty(product.costPrice.toString()),
          minimumQuantity: ProductMinimumQuantity.dirty(
            ProductMinimumQuantityValue(
              quantity: product.minimumQuantity.toString(),
              unitOfMeasure: product.unitOfMeasure,
            ),
          ),
          category: ProductCategory.dirty(product.categoryId),
          isEditing: true,
        ),
      );

  /// Validates all form fields before submission.
  bool validateForm() {
    final current = state;

    final validatedState = current.copyWith(
      name: ProductName.dirty(current.name.value),
      description: ProductDescription.dirty(current.description.value),
      price: ProductPrice.dirty(current.price.value),
      costPrice: ProductCostPrice.dirty(current.costPrice.value),
      minimumQuantity: ProductMinimumQuantity.dirty(
        current.minimumQuantity.value,
      ),
      category: ProductCategory.dirty(current.category.value),
      clearErrorMessage: true,
      clearSavedProduct: true,
    );

    emit(validatedState);

    return validatedState.isValid;
  }

  /// Updates the product name.
  void onNameChanged(String value) {
    _emit(state.copyWith(name: ProductName.dirty(value)));
  }

  /// Updates the product description.
  void onDescriptionChanged(String value) {
    _emit(state.copyWith(description: ProductDescription.dirty(value)));
  }

  /// Updates the product selling price.
  void onPriceChanged(String value) {
    _emit(state.copyWith(price: ProductPrice.dirty(value)));
  }

  /// Updates the product cost price.
  void onCostPriceChanged(String value) {
    _emit(state.copyWith(costPrice: ProductCostPrice.dirty(value)));
  }

  /// Updates the product minimum quantity.
  void onMinimumQuantityChanged(String value) {
    final current = state.minimumQuantity.value;

    _emit(
      state.copyWith(
        minimumQuantity: ProductMinimumQuantity.dirty(
          ProductMinimumQuantityValue(
            quantity: value,
            unitOfMeasure: current.unitOfMeasure,
          ),
        ),
      ),
    );
  }

  /// Updates the product category.
  void onCategoryChanged(int? value) {
    if (state.isEditing) return;

    _emit(state.copyWith(category: ProductCategory.dirty(value)));
  }

  /// Updates the product unit of measure.
  void onUnitOfMeasureChanged(UnitOfMeasure value) {
    if (state.isEditing) return;

    final current = state.minimumQuantity.value;

    _emit(
      state.copyWith(
        minimumQuantity: ProductMinimumQuantity.dirty(
          ProductMinimumQuantityValue(
            quantity: current.quantity,
            unitOfMeasure: value,
          ),
        ),
      ),
    );
  }

  /// Marks the form as submitting.
  void startSubmitting() {
    emit(
      state.copyWith(
        isSubmitting: true,
        clearErrorMessage: true,
        clearSavedProduct: true,
      ),
    );
  }

  /// Marks the form as no longer submitting.
  void finishSubmitting() {
    emit(state.copyWith(isSubmitting: false));
  }

  void _emit(ProductFormState newState) {
    if (state.isSubmitting) return;

    emit(newState.copyWith(clearErrorMessage: true, clearSavedProduct: true));
  }

  /// Resets the form after successfully creating a product.
  void reset() {
    if (state.isEditing) return;

    emit(ProductFormState(resetKey: state.resetKey + 1));
  }
}
