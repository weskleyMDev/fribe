import 'dart:convert';

import 'package:equatable/equatable.dart';

/// A data model for creating a category.
final class CategoryCreate extends Equatable {
  /// Creates a category creation request with the given [name].
  const new({required this.name});

  /// The name of the category.
  final String name;

  /// Converts this category creation request to a map.
  Map<String, dynamic> toMap() => <String, dynamic>{'name': name};

  /// Converts this category creation request to JSON.
  String toJson() => json.encode(toMap());

  @override
  List<Object?> get props => [name];
}
