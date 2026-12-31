import 'package:material_ui/material_ui.dart';

/// A placeholder shown before a product search is started.
class ProductsInitial extends StatelessWidget {
  /// Creates a [ProductsInitial] widget.
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return const Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(Icons.inventory_2_outlined, size: 64, color: Colors.grey),
          SizedBox(height: 16),
          Text(
            'Busque por um produto',
            style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
          ),
          SizedBox(height: 8),
          Text(
            'Digite o nome do produto para começar sua pesquisa.',
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }
}
