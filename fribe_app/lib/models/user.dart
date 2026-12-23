import 'package:equatable/equatable.dart';
import 'package:fribe_app/models/role.dart';

final class User extends Equatable {
  final int id;
  final String name;
  final String email;
  final DateTime createdAt;
  final Role role;

  const User({
    required this.id,
    required this.name,
    required this.email,
    required this.createdAt,
    required this.role,
  });

  factory User.fromJson(Map<String, dynamic> response) => User(
    id: response['id'] as int,
    name: response['name'] as String,
    email: response['email'] as String,
    createdAt: DateTime.parse(response['created_at'] as String),
    role: Role.fromJson(response['role'] as Map<String, dynamic>),
  );

  @override
  List<Object?> get props => [id, name, email, createdAt, role];
}
