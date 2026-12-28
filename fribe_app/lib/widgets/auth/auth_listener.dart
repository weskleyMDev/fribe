import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:material_ui/material_ui.dart';

/// Listens for authentication errors and displays them in a snack bar.
final class AuthListener extends StatelessWidget {
  /// Creates an authentication error listener.
  const new({super.key, required this.child});

  /// The widget below this listener in the widget tree.
  final Widget child;

  @override
  Widget build(BuildContext context) {
    return BlocListener<AuthBloc, AuthState>(
      listenWhen: (previous, current) =>
          current is AuthLogoutError || current is AuthRevokeAllSessionsError,
      listener: (context, state) {
        final message = switch (state) {
          AuthLogoutError(:final message) => message,
          AuthRevokeAllSessionsError(:final message) => message,
          _ => null,
        };
        if (message != null) {
          ScaffoldMessenger.of(context)
            ..hideCurrentSnackBar()
            ..showSnackBar(SnackBar(content: Text(message)));
        }
      },
      child: child,
    );
  }
}
