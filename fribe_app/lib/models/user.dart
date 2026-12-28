import 'package:equatable/equatable.dart';
import 'package:fribe_app/models/role.dart';

/// Represents an application user.
final class User extends Equatable {
  /// Creates a user.
  const new({
    required this.id,
    required this.name,
    required this.email,
    required this.createdAt,
    required this.role,
  });

  /// Creates a user from a JSON response.
  factory fromJson(Map<String, dynamic> response) => User(
    id: response['id'] as int,
    name: response['name'] as String,
    email: response['email'] as String,
    createdAt: DateTime.parse(response['created_at'] as String),
    role: Role.fromJson(response['role'] as Map<String, dynamic>),
  );

  /// The user's unique identifier.
  final int id;

  /// The user's name.
  final String name;

  /// The user's email address.
  final String email;

  /// When the user was created.
  final DateTime createdAt;

  /// The user's role.
  final Role role;

  @override
  List<Object?> get props => [id, name, email, createdAt, role];
}
