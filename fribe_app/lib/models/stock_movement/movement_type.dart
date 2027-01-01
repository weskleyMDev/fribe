/// Defines whether stock is added to or removed from inventory.
enum MovementType {
  /// Represents stock entering inventory.
  entry('entry'),

  /// Represents stock leaving inventory.
  exit('exit');

  /// Creates a movement type with the given serialized [value].
  new(this.value);

  /// Creates a movement type from its serialized [value].
  factory fromMap(String value) {
    return MovementType.values.firstWhere(
      (unit) => unit.value == value,
      orElse: () => throw FormatException(
        'Invalid movement type: "$value". '
        'Expected one of: ${MovementType.values.map((unit) {
          return unit.value;
        }).join(', ')}.',
      ),
    );
  }

  /// The serialized value of this movement type.
  final String value;

  /// Returns the serialized value of this movement type.
  String toMap() => value;
}
