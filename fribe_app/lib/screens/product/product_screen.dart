import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:fribe_app/screens/product/widgets/app_bar.dart';
import 'package:fribe_app/screens/product/widgets/body_initial.dart';
import 'package:fribe_app/screens/product/widgets/body_list.dart';
import 'package:fribe_app/screens/product/widgets/body_not_found.dart';
import 'package:fribe_app/screens/product/widgets/errors.dart';
import 'package:fribe_app/screens/product/widgets/search_bar.dart';
import 'package:material_ui/material_ui.dart';

/// A page that displays products and provides product search and pagination.
class ProductsPage extends StatelessWidget {
  ///
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: const ProductsAppBar(),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            const ProductsSearchBar(),

            const SizedBox(height: 24),

            Expanded(
              child: BlocBuilder<ProductCubit, ProductState>(
                builder: (context, state) {
                  return switch (state) {
                    ProductInitial() => const ProductsInitial(),

                    ProductLoading() => const Center(
                      child: CircularProgressIndicator(),
                    ),

                    ProductSuccess(:final products) =>
                      products.isEmpty
                          ? const ProductsNotFound()
                          : ProductsList(products: products),

                    ProductLoadingMore(:final products) => ProductsList(
                      products: products,
                      isLoadingMore: true,
                    ),

                    ProductLoadMoreFailure(:final products) => ProductsList(
                      products: products,
                      hasMoreError: true,
                    ),

                    ProductFailure() => ProductsError(
                      message: state.message,
                      onRetry: () async {
                        await context.read<ProductCubit>().refresh();
                      },
                    ),

                    _ => const SizedBox.shrink(),
                  };
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}
