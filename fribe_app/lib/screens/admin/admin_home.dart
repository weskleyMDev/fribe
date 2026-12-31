import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/core/localization/localization_extension.dart';
import 'package:fribe_app/widgets/auth/auth_listener.dart';
import 'package:fribe_app/widgets/user/app_bar/user_app_bar.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

/// The home screen for administrators.
final class AdminHomeScreen extends StatelessWidget {
  ///
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return AuthListener(
      child: BlocBuilder<AuthBloc, AuthState>(
        builder: (context, state) {
          final user = state.user;

          if (user != null) {
            return Scaffold(
              appBar: UserAppBar(state: state),
              body: Center(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      context.l10n.welcomeUser(user.name),
                      style: Theme.of(context).textTheme.headlineSmall,
                    ),
                    const SizedBox(height: 8),
                    Text(context.l10n.userProfile(user.role.name)),
                    const SizedBox(height: 8),
                    ElevatedButton(
                      onPressed: () => context.pushNamed('product-create'),
                      child: const Text('Product'),
                    ),
                  ],
                ),
              ),
            );
          }

          return const Scaffold(
            body: Center(child: CircularProgressIndicator()),
          );
        },
      ),
    );
  }
}
