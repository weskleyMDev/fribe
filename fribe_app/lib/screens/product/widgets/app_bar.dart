import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

/// Application bar for the products screen.
class ProductsAppBar extends StatelessWidget implements PreferredSizeWidget {
  ///
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return AppBar(
      leading: BackButton(onPressed: () => context.go('/admin')),
      title: const Text('Produtos'),
      actions: [
        IconButton(
          onPressed: () => context.pushNamed('product-create'),
          icon: const Icon(Icons.add),
        ),
      ],
    );
  }

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);
}
