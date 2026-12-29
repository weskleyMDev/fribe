import 'dart:convert';

import 'package:decimal/decimal.dart';
import 'package:equatable/equatable.dart';
import 'package:fribe_app/models/product/unit_of_measure.dart';

/// A product response returned by the API.
final class ProductResponse extends Equatable {
  ///
  const new({
    required this.id,
    required this.sku,
    required this.name,
    required this.minimumQuantity,
    required this.quantity,
    required this.costPrice,
    required this.price,
    required this.categoryId,
    required this.category,
    required this.unitOfMeasure,
    required this.createdAt,
    required this.updatedAt,
    this.description,
  });

  /// Creates a product response from a deserialized API map.
  factory fromMap(Map<String, dynamic> map) {
    return ProductResponse(
      id: map['id'] as int,
      sku: map['sku'] as String,
      name: map['name'] as String,
      description: map['description'] as String?,
      minimumQuantity: Decimal.parse(map['minimum_quantity'] as String),
      quantity: Decimal.parse(map['quantity'] as String),
      costPrice: Decimal.parse(map['cost_price'] as String),
      price: Decimal.parse(map['price'] as String),
      categoryId: map['category_id'] as int,
      category: map['category'] as String,
      unitOfMeasure: UnitOfMeasure.fromMap(map['unit_of_measure'] as String),
      createdAt: DateTime.parse(map['created_at'] as String),
      updatedAt: DateTime.parse(map['updated_at'] as String),
    );
  }

  /// Creates a product response from a JSON string.
  factory fromJson(String source) =>
      ProductResponse.fromMap(json.decode(source) as Map<String, dynamic>);

  /// The unique identifier of the product.
  final int id;

  /// The stock keeping unit of the product.
  final String sku;

  /// The name of the product.
  final String name;

  /// An optional description of the product.
  final String? description;

  /// The minimum quantity that should be kept in stock.
  final Decimal minimumQuantity;

  /// The current quantity of the product in stock.
  final Decimal quantity;

  /// The cost price of the product.
  final Decimal costPrice;

  /// The sale price of the product.
  final Decimal price;

  /// The category ID of the product.
  final int categoryId;

  /// The category of the product.
  final String category;

  /// The unit used to measure the product.
  final UnitOfMeasure unitOfMeasure;

  /// The date and time when the product was created.
  final DateTime createdAt;

  /// The date and time when the product was last updated.
  final DateTime updatedAt;

  @override
  String toString() {
    return 'ProductResponse(id: $id, sku: $sku, name: $name, '
        'description: $description, minimumQuantity: $minimumQuantity, '
        'quantity: $quantity, costPrice: $costPrice, price: $price, '
        'category: $category, unitOfMeasure: $unitOfMeasure, '
        'createdAt: $createdAt, updatedAt: $updatedAt)';
  }

  @override
  List<Object?> get props => [
    id,
    sku,
    name,
    description,
    minimumQuantity,
    quantity,
    costPrice,
    price,
    categoryId,
    category,
    unitOfMeasure,
    createdAt,
    updatedAt,
  ];
}
