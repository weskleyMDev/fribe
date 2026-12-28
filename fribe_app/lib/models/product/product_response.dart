import 'dart:convert';

import 'package:decimal/decimal.dart';
import 'package:equatable/equatable.dart';

enum UnitOfMeasure {
  kg('kg'),
  un('un');

  final String value;
  const UnitOfMeasure(this.value);

  factory UnitOfMeasure.fromMap(String value) {
    return UnitOfMeasure.values.firstWhere((unit) => unit.value == value);
  }

  String toMap() => value;
}

final class ProductResponse extends Equatable {
  final int id;
  final String sku;
  final String name;
  final String? description;
  final Decimal minimumQuantity;
  final Decimal quantity;
  final Decimal costPrice;
  final Decimal price;
  final String category;
  final UnitOfMeasure unitOfMeasure;
  final DateTime createdAt;
  final DateTime updatedAt;

  const ProductResponse({
    required this.id,
    required this.sku,
    required this.name,
    this.description,
    required this.minimumQuantity,
    required this.quantity,
    required this.costPrice,
    required this.price,
    required this.category,
    required this.unitOfMeasure,
    required this.createdAt,
    required this.updatedAt,
  });

  Map<String, dynamic> toMap() {
    return <String, dynamic>{
      'id': id,
      'sku': sku,
      'name': name,
      'description': description,
      'minimumQuantity': minimumQuantity.toString(),
      'quantity': quantity.toString(),
      'costPrice': costPrice.toString(),
      'price': price.toString(),
      'category': category,
      'unitOfMeasure': unitOfMeasure.toMap(),
      'createdAt': createdAt.toUtc().toIso8601String(),
      'updatedAt': updatedAt.toUtc().toIso8601String(),
    };
  }

  factory ProductResponse.fromMap(Map<String, dynamic> map) {
    return ProductResponse(
      id: map['id'] as int,
      sku: map['sku'] as String,
      name: map['name'] as String,
      description: map['description'] as String?,
      minimumQuantity: Decimal.parse(map['minimum_quantity'] as String),
      quantity: Decimal.parse(map['quantity'] as String),
      costPrice: Decimal.parse(map['cost_price'] as String),
      price: Decimal.parse(map['price'] as String),
      category: map['category'] as String,
      unitOfMeasure: UnitOfMeasure.fromMap(map['unit_of_measure'] as String),
      createdAt: DateTime.parse(map['created_at'] as String),
      updatedAt: DateTime.parse(map['updated_at'] as String),
    );
  }

  String toJson() => json.encode(toMap());

  factory ProductResponse.fromJson(String source) =>
      ProductResponse.fromMap(json.decode(source) as Map<String, dynamic>);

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
    category,
    unitOfMeasure,
    createdAt,
    updatedAt,
  ];
}
