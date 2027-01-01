import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/cubits/product/product_cubit.dart';
import 'package:material_ui/material_ui.dart';

/// A search bar for filtering the product list.
class ProductsSearchBar extends StatelessWidget {
  /// Creates a products search bar.
  const new({required this.controller, super.key});

  ///
  final TextEditingController controller;

  @override
  Widget build(BuildContext context) {
    return TextField(
      controller: controller,
      onChanged: (value) async {
        await context.read<ProductCubit>().searchProducts(value);
      },
      decoration: InputDecoration(
        hintText: 'Buscar produto...',
        prefixIcon: const Icon(Icons.search),
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
        contentPadding: const EdgeInsets.symmetric(vertical: 14),
      ),
    );
  }
}
