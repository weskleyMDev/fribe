import 'package:fribe_app/core/errs/api_exceptions.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/models/category/category_response.dart';

/// Provides category-related API operations.
final class CategoryService {
  ///
  const new({required this._apiClient});

  static const String _prefix = '/admin/categories';

  final ApiClient _apiClient;

  /// Fetches the available categories.
  Future<CategoryResponse> getCategories() async {
    final response = await _apiClient.get<Map<String, dynamic>>('$_prefix/');
    final data = response.data;
    if (data == null) {
      throw const ApiException(message: '');
    }

    return CategoryResponse.fromMap(data);
  }
}
