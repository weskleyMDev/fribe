import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/core/localization/localization_extension.dart';
import 'package:material_ui/material_ui.dart';

/// Displays the application's startup and authentication status.
final class SplashScreen extends StatelessWidget {
  ///
  const new({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: BlocBuilder<AuthBloc, AuthState>(
        builder: (context, state) {
          if (state is AuthSessionError) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(Icons.error_outline, size: 48),
                    const SizedBox(height: 16),
                    Text(state.message, textAlign: TextAlign.center),
                    const SizedBox(height: 24),
                    FilledButton(
                      onPressed: () {
                        context.read<AuthBloc>().add(
                          const AuthSessionCheckRequested(),
                        );
                      },
                      child: Text(context.l10n.tryAgain),
                    ),
                  ],
                ),
              ),
            );
          }

          return const Center(child: CircularProgressIndicator());
        },
      ),
    );
  }
}
