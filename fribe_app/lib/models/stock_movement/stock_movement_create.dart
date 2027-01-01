import 'dart:convert';

import 'package:decimal/decimal.dart';
import 'package:equatable/equatable.dart';
import 'package:fribe_app/models/stock_movement/movement_reason.dart';
import 'package:fribe_app/models/stock_movement/movement_type.dart';

/// Data used to create a stock movement.
class StockMovementCreate extends Equatable {
  /// Creates data for a stock movement.
  const new({
    required this.productId,
    required this.movementType,
    required this.quantity,
    required this.reason,
  });

  /// The identifier of the product involved in the movement.
  final int productId;

  /// Whether the stock quantity is increased or decreased.
  final MovementType movementType;

  /// The quantity moved.
  final Decimal quantity;

  /// The reason for the movement.
  final MovementReason reason;

  @override
  List<Object> get props => [productId, movementType, quantity, reason];

  /// Returns a copy with the provided values replaced.
  StockMovementCreate copyWith({
    int? productId,
    MovementType? movementType,
    Decimal? quantity,
    MovementReason? reason,
  }) {
    return StockMovementCreate(
      productId: productId ?? this.productId,
      movementType: movementType ?? this.movementType,
      quantity: quantity ?? this.quantity,
      reason: reason ?? this.reason,
    );
  }

  /// Converts this stock movement data to a map.
  Map<String, dynamic> toMap() {
    return <String, dynamic>{
      'product_id': productId,
      'movement_type': movementType.toMap(),
      'quantity': quantity.toString(),
      'reason': reason.toMap(),
    };
  }

  /// Converts this stock movement data to JSON.
  String toJson() => json.encode(toMap());

  @override
  bool get stringify => true;
}
