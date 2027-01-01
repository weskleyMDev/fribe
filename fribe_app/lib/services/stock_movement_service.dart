import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/models/stock_movement/stock_movement_create.dart';
import 'package:fribe_app/models/stock_movement/stock_movement_response.dart';
import 'package:fribe_app/services/utils_service.dart';

/// Provides operations for retrieving stock movements.
class StockMovementService {
  /// Creates a [StockMovementService] with the given [ApiClient].
  const new({required this._apiClient});

  static const String _prefix = '/admin/stock-movements';

  final ApiClient _apiClient;

  /// Retrieves all stock movements.
  Future<List<StockMovementResponse>> getAll({int skip = 0}) async {
    final response = await _apiClient.get<List<dynamic>>(
      '$_prefix/',
      queryParameters: {'skip': skip},
    );

    final data = validateResponseData(response);

    return parseResponseData<List<dynamic>, List<StockMovementResponse>>(
      data,
      (items) => items
          .map(
            (json) => StockMovementResponse.fromMap(
              Map<String, dynamic>.from(json as Map),
            ),
          )
          .toList(),
    );
  }

  /// Creates a new stock movement.
  Future<StockMovementResponse> create({
    required StockMovementCreate stockMovement,
  }) async {
    final response = await _apiClient.post<Map<String, dynamic>>(
      '$_prefix/',
      data: stockMovement.toMap(),
    );

    final data = validateResponseData(response);

    return parseResponseData<Map<String, dynamic>, StockMovementResponse>(
      data,
      StockMovementResponse.fromMap,
    );
  }
}
