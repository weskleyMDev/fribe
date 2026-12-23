import 'package:equatable/equatable.dart';

final class Role extends Equatable {
  final String name;
  final String description;

  const Role({required this.name, required this.description});

  factory Role.fromJson(Map<String, dynamic> response) => Role(
    name: response['name'] as String,
    description: response['description'] as String,
  );

  @override
  List<Object?> get props => [name, description];
}
