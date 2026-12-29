import 'dart:convert';

import 'package:equatable/equatable.dart';

/// Represents a category returned by the API.
final class CategoryResponse extends Equatable {
  ///
  const new({required this.id, required this.name});

  /// Creates a [CategoryResponse] from a decoded map.
  factory fromMap(Map<String, dynamic> map) =>
      CategoryResponse(id: map['id'] as int, name: map['name'] as String);

  /// Creates a [CategoryResponse] from a JSON string.
  factory fromJson(String source) =>
      CategoryResponse.fromMap(json.decode(source) as Map<String, dynamic>);

  /// The category identifier.
  final int id;

  /// The category name.
  final String name;

  @override
  String toString() => 'CategoryResponse(id: $id, name: $name)';

  @override
  List<Object?> get props => [id, name];
}
