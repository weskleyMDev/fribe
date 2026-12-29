import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/models/category/category_create.dart';
import 'package:fribe_app/models/category/category_response.dart';

/// Provides category-related API operations.
final class CategoryService {
  ///
  const new({required this._apiClient});

  static const String _prefix = '/admin/categories';

  final ApiClient _apiClient;

  /// Fetches the available categories.
  Future<List<CategoryResponse>> getAll() async {
    final response = await _apiClient.get<List<Map<String, dynamic>>>(
      '$_prefix/',
    );
    final data = response.data;

    if (data == null) {
      throw ApiException(
        message: 'The server returned an empty user response.',
        statusCode: response.statusCode,
      );
    }

    return data.map(CategoryResponse.fromMap).toList();
  }

  /// Creates a new category.
  Future<CategoryResponse> create(CategoryCreate category) async {
    final response = await _apiClient.post<Map<String, dynamic>>(
      '$_prefix/',
      data: category.toMap(),
    );

    final data = response.data;

    if (data == null) {
      throw ApiException(
        message: 'The server returned an empty user response.',
        statusCode: response.statusCode,
      );
    }

    return CategoryResponse.fromMap(data);
  }
}
