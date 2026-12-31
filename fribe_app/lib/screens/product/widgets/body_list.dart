import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:fribe_app/models/product/product_response.dart';
import 'package:fribe_app/screens/product/widgets/card.dart';
import 'package:material_ui/material_ui.dart';

/// A scrollable list of products with pagination support.
class ProductsList extends StatefulWidget {
  /// Creates a product list.
  const new({
    super.key,
    required this.products,
    this.isLoadingMore = false,
    this.hasMoreError = false,
  });

  /// The products currently displayed in the list.
  final List<ProductResponse> products;

  /// Whether another page of products is currently loading.
  final bool isLoadingMore;

  /// Whether loading another page failed.
  final bool hasMoreError;

  @override
  State<ProductsList> createState() => _ProductsListState();
}

class _ProductsListState extends State<ProductsList> {
  final ScrollController _scrollController = ScrollController();

  @override
  void initState() {
    super.initState();

    _scrollController.addListener(_onScroll);
  }

  Future<void> _onScroll() async {
    if (_scrollController.position.extentAfter < 200) {
      await context.read<ProductCubit>().loadMore();
    }
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return ListView.separated(
      controller: _scrollController,
      itemCount:
          widget.products.length +
          (widget.isLoadingMore || widget.hasMoreError ? 1 : 0),
      separatorBuilder: (_, _) => const SizedBox(height: 12),
      itemBuilder: (context, index) {
        if (index >= widget.products.length) {
          if (widget.hasMoreError) {
            return Center(
              child: TextButton.icon(
                onPressed: () async {
                  await context.read<ProductCubit>().loadMore();
                },
                icon: const Icon(Icons.refresh),
                label: const Text('Tentar carregar mais'),
              ),
            );
          }

          return const Padding(
            padding: EdgeInsets.all(16),
            child: Center(child: CircularProgressIndicator()),
          );
        }

        final product = widget.products[index];

        return ProductCard(product: product);
      },
    );
  }
}
