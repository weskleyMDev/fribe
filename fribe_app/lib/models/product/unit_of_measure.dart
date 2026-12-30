/// The unit used to measure a product.
enum UnitOfMeasure {
  /// Kilograms.
  kg('kg'),

  /// Individual units.
  un('un');

  new(this.value);

  /// Creates a unit of measure from its serialized value.
  factory fromMap(String value) {
    return UnitOfMeasure.values.firstWhere(
      (unit) => unit.value == value,
      orElse: () => throw FormatException(
        'Invalid unit of measure: "$value". '
        'Expected one of: ${UnitOfMeasure.values.map((unit) {
          return unit.value;
        }).join(', ')}.',
      ),
    );
  }

  /// The serialized value of the unit.
  final String value;

  /// Returns the serialized value of the unit.
  String toMap() => value;
}
