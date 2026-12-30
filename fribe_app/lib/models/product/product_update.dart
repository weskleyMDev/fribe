import 'dart:convert';

import 'package:decimal/decimal.dart';
import 'package:equatable/equatable.dart';

const _unset = Object();

/// A payload used to update an existing product.
final class ProductUpdate extends Equatable {
  ///
  const new({
    this.name,
    this.description = _unset,
    this.minimumQuantity,
    this.costPrice,
    this.price,
  });

  /// Creates an update without modifying the description.
  const new withoutDescription({
    this.name,
    this.minimumQuantity,
    this.costPrice,
    this.price,
  }) : description = _unset;

  /// The updated product name.
  final String? name;

  /// The updated product description, or null to clear it.
  final Object? description;

  /// The updated minimum quantity.
  final Decimal? minimumQuantity;

  /// The updated cost price.
  final Decimal? costPrice;

  /// The updated selling price.
  final Decimal? price;

  /// Converts this update payload to a map suitable for a JSON request.
  Map<String, dynamic> toMap() {
    final map = <String, dynamic>{};

    if (name != null) {
      map['name'] = name;
    }

    if (!identical(description, _unset)) {
      map['description'] = description;
    }

    if (minimumQuantity != null) {
      map['minimum_quantity'] = minimumQuantity.toString();
    }

    if (costPrice != null) {
      map['cost_price'] = costPrice.toString();
    }

    if (price != null) {
      map['price'] = price.toString();
    }

    return map;
  }

  /// Converts this update payload to a JSON-encoded string.
  String toJson() => json.encode(toMap());

  @override
  List<Object?> get props => [
    name,
    if (identical(description, _unset)) null else description,
    minimumQuantity,
    costPrice,
    price,
  ];
}
