import 'package:fribe_app/core/errs/serialization_exception.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/models/category/category_create.dart';
import 'package:fribe_app/models/category/category_response.dart';
import 'package:fribe_app/services/utils_service.dart';

/// Provides category-related API operations.
final class CategoryService {
  ///
  const new({required this._apiClient});

  static const String _prefix = '/admin/categories';

  final ApiClient _apiClient;

  /// Fetches the available categories.
  Future<List<CategoryResponse>> getAll() async {
    final response = await _apiClient.get<List<dynamic>>('$_prefix/');

    final data = validateResponseData(response);

    try {
      return data.map((json) {
        if (json is! Map) {
          throw const FormatException(
            'Category response must be a JSON object.',
          );
        }

        return CategoryResponse.fromMap(Map<String, dynamic>.from(json));
      }).toList();
    } on Object catch (error, stackTrace) {
      Error.throwWithStackTrace(
        SerializationException(
          message: 'Failed to deserialize categories response.',
          cause: error,
          stackTrace: stackTrace,
        ),
        stackTrace,
      );
    }
  }

  /// Creates a new category.
  Future<CategoryResponse> create(CategoryCreate category) async {
    final response = await _apiClient.post<Map<String, dynamic>>(
      '$_prefix/',
      data: category.toMap(),
    );

    final data = validateResponseData(response);

    try {
      return CategoryResponse.fromMap(data);
    } on Object catch (error, stackTrace) {
      Error.throwWithStackTrace(
        SerializationException(
          message: 'Failed to deserialize created category response.',
          cause: error,
          stackTrace: stackTrace,
        ),
        stackTrace,
      );
    }
  }
}
