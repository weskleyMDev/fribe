/// Defines the reason for a stock movement.
enum MovementReason {
  /// A stock adjustment made to reconcile inventory counts.
  inventoryAdjustment('inventory_adjustment'),

  /// A sale that reduces the stock quantity.
  sale('sale'),

  /// Stock used internally by the business.
  ownUse('own_use'),

  /// A cancellation that reverses a previous sale.
  saleCancellation('sale_cancellation');

  new(this.value);

  factory fromMap(String value) {
    return MovementReason.values.firstWhere(
      (unit) => unit.value == value,
      orElse: () => throw FormatException(
        'Invalid movement reason: "$value". '
        'Expected one of: ${MovementReason.values.map((unit) {
          return unit.value;
        }).join(', ')}.',
      ),
    );
  }

  /// The serialized value used to represent this movement reason.
  final String value;

  /// Converts this movement reason to its serialized value.
  String toMap() => value;
}
