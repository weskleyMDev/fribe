part of 'interfaces/istock_movement_repository.dart';

/// Repository implementation for stock movement operations.
final class StockMovementRepository implements IStockMovementRepository {
  ///
  new({required this._movementService});

  final StockMovementService _movementService;

  @override
  Future<StockMovementResponse> create(StockMovementCreate stockMovement) =>
      _movementService.create(stockMovement: stockMovement);

  @override
  Future<List<StockMovementResponse>> getAll({int skip = 0}) =>
      _movementService.getAll(skip: skip);
}
