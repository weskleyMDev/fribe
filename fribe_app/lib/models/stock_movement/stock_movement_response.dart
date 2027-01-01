import 'dart:convert';

import 'package:decimal/decimal.dart';
import 'package:equatable/equatable.dart';
import 'package:fribe_app/models/stock_movement/movement_reason.dart';
import 'package:fribe_app/models/stock_movement/movement_type.dart';

/// A stock movement response returned by the API.
class StockMovementResponse extends Equatable {
  /// Creates a [StockMovementResponse].
  const new({
    required this.id,
    required this.movementType,
    required this.productName,
    required this.quantity,
    required this.movementReason,
    required this.createdAt,
    required this.userName,
    this.saleId,
  });

  /// Creates a [StockMovementResponse] from a map.
  factory fromMap(Map<String, dynamic> map) {
    return StockMovementResponse(
      id: map['id'] as int,
      movementType: MovementType.fromMap(map['movement_type'] as String),
      productName: map['product_name'] as String,
      quantity: Decimal.parse(map['quantity'] as String),
      movementReason: MovementReason.fromMap(map['movement_reason'] as String),
      createdAt: DateTime.parse(map['created_at'] as String),
      userName: map['user_name'] as String,
      saleId: map['sale_id'] != null ? map['sale_id'] as int : null,
    );
  }

  /// Creates a [StockMovementResponse] from a JSON string.
  factory fromJson(String source) => StockMovementResponse.fromMap(
    json.decode(source) as Map<String, dynamic>,
  );

  /// The unique identifier of the stock movement.
  final int id;

  /// The type of this stock movement.
  final MovementType movementType;

  /// The name of the product involved in this stock movement.
  final String productName;

  /// The quantity involved in this stock movement.
  final Decimal quantity;

  /// The reason for this stock movement.
  final MovementReason movementReason;

  /// The date and time when this stock movement was created.
  final DateTime createdAt;

  /// The name of the user who created this stock movement.
  final String userName;

  /// The unique identifier of the sale associated with this movement, if any.
  final int? saleId;

  @override
  List<Object?> get props {
    return [
      id,
      movementType,
      productName,
      quantity,
      movementReason,
      createdAt,
      userName,
      saleId,
    ];
  }

  @override
  bool get stringify => true;
}
