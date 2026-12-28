import 'package:equatable/equatable.dart';

/// A role with a name and description.
final class Role extends Equatable {
  /// Creates a role.
  const new({required this.name, required this.description});

  /// Creates a role from a JSON response.
  factory fromJson(Map<String, dynamic> response) => Role(
    name: response['name'] as String,
    description: response['description'] as String,
  );

  /// The role name.
  final String name;

  /// The role description.
  final String description;

  @override
  List<Object?> get props => [name, description];
}
