import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/utils/formatters/formatters.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

/// A card that displays product information and opens the product editor.
class ProductCard extends StatelessWidget {
  /// Creates a product card for [product].
  const new({super.key, required this.product});

  /// The product displayed by this card.
  final ProductResponse product;

  @override
  Widget build(BuildContext context) {
    return Card(
      elevation: 0,
      margin: EdgeInsets.zero,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: BorderSide(color: Colors.grey.shade300),
      ),
      child: ListTile(
        onTap: () async {
          await context.pushNamed('product-edit', extra: product);
        },
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
        leading: Container(
          width: 48,
          height: 48,
          decoration: BoxDecoration(
            color: Colors.grey.shade100,
            borderRadius: BorderRadius.circular(8),
          ),
          child: const Icon(Icons.inventory_2_outlined),
        ),
        title: Text(
          product.name,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
          style: const TextStyle(fontWeight: FontWeight.w600),
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const SizedBox(height: 4),
            Text('SKU: ${product.sku}', overflow: TextOverflow.ellipsis),
            const SizedBox(height: 4),
            Text(
              product.category,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
            ),
            const SizedBox(height: 4),
            Text(
              'Estoque: '
              '${DecimalFormatter.format(product.quantity, locale: 'pt_BR')} '
              '• ${product.unitOfMeasure.value}',
            ),
          ],
        ),
        trailing: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            Text(
              CurrencyFormatter.format(
                product.price,
                locale: 'pt_BR',
                currencyCode: 'BRL',
              ),
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            const Icon(Icons.chevron_right, size: 20, color: Colors.grey),
          ],
        ),
      ),
    );
  }
}
