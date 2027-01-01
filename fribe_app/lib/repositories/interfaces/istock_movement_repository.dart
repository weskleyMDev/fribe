import 'package:fribe_app/models/stock_movement/stock_movement_create.dart';
import 'package:fribe_app/models/stock_movement/stock_movement_response.dart';
import 'package:fribe_app/services/stock_movement_service.dart';

part '../stock_movement_repository.dart';

/// Provides access to stock movement records.
abstract interface class IStockMovementRepository {
  /// Retrieves stock movements, starting from [skip].
  Future<List<StockMovementResponse>> getAll({int skip = 0});

  /// Creates a stock movement from [stockMovement].
  Future<StockMovementResponse> create(StockMovementCreate stockMovement);
}
