import 'dart:convert';

import 'package:decimal/decimal.dart';
import 'package:equatable/equatable.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';

/// A payload used to create a product through the API.
final class ProductCreate extends Equatable {
  /// Creates a product payload for the API.
  new({
    required this.name,
    required this.price,
    required this.categoryId,
    required this.unitOfMeasure,
    Decimal? minimumQuantity,
    Decimal? costPrice,
    this.description,
  }) : minimumQuantity = minimumQuantity ?? Decimal.zero,
       costPrice = costPrice ?? Decimal.zero;

  /// The name of the product.
  final String name;

  /// An optional description of the product.
  final String? description;

  /// The minimum quantity that should be kept in stock.
  final Decimal minimumQuantity;

  /// The cost price of the product.
  final Decimal costPrice;

  /// The sale price of the product.
  final Decimal price;

  /// The category ID of the product.
  final int categoryId;

  /// The unit used to measure the product.
  final UnitOfMeasure unitOfMeasure;

  /// Converts this product response to a serializable API map.
  Map<String, dynamic> toMap() {
    return <String, dynamic>{
      'name': name,
      'description': description,
      'minimum_quantity': minimumQuantity.toString(),
      'cost_price': costPrice.toString(),
      'price': price.toString(),
      'unit_of_measure': unitOfMeasure.toMap(),
      'category_id': categoryId,
    };
  }

  /// Converts this product response to a JSON string.
  String toJson() => json.encode(toMap());

  @override
  List<Object?> get props => [
    name,
    description,
    minimumQuantity,
    costPrice,
    price,
    categoryId,
    unitOfMeasure,
  ];
}
