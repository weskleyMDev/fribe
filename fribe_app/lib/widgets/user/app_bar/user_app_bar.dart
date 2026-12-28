import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/core/localization/localization_extension.dart';
import 'package:material_ui/material_ui.dart';

/// App bar shown on user-related screens.
final class UserAppBar extends StatelessWidget implements PreferredSizeWidget {
  ///
  const new({required this.state, super.key});

  /// The current authentication state used to represent in-progress operations.
  final AuthState state;

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);

  @override
  Widget build(BuildContext context) {
    return AppBar(
      title: const Text('Home'),
      actions: [
        Builder(
          builder: (context) {
            final isLoggingOut = state is AuthLoggingOut;
            final isRevokingAll = state is AuthRevokingAllSessions;

            final isAuthOperationInProgress = isLoggingOut || isRevokingAll;

            return Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                IconButton(
                  tooltip: context.l10n.exit,
                  onPressed: isAuthOperationInProgress
                      ? null
                      : () {
                          context.read<AuthBloc>().add(
                            const AuthLogoutRequested(),
                          );
                        },
                  icon: isLoggingOut
                      ? const SizedBox(
                          width: 20,
                          height: 20,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      : const Icon(Icons.logout),
                ),
                PopupMenuButton<String>(
                  enabled: !isAuthOperationInProgress,
                  tooltip: context.l10n.moreOptions,
                  onSelected: (value) async {
                    if (value == 'revoke_all') {
                      final confirmed = await showDialog<bool>(
                        context: context,
                        builder: (dialogContext) {
                          return _revokeAllConfirmDialog(
                            context,
                            dialogContext,
                          );
                        },
                      );

                      if (confirmed == true && context.mounted) {
                        context.read<AuthBloc>().add(
                          const AuthRevokeAllSessionsRequested(),
                        );
                      }
                    }
                  },
                  itemBuilder: (context) => [
                    PopupMenuItem<String>(
                      value: 'revoke_all',
                      child: Row(
                        children: [
                          const Icon(Icons.security, color: Colors.red),
                          const SizedBox(width: 12),
                          Text(context.l10n.revokeAllSessions),
                        ],
                      ),
                    ),
                  ],
                  icon: isRevokingAll
                      ? const SizedBox(
                          width: 20,
                          height: 20,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      : const Icon(Icons.more_vert),
                ),
              ],
            );
          },
        ),
      ],
    );
  }

  AlertDialog _revokeAllConfirmDialog(
    BuildContext context,
    BuildContext dialogContext,
  ) {
    return AlertDialog(
      title: Text('${context.l10n.revokeAllSessions}?'),
      content: Text(context.l10n.revokeAllSessionsWarning),
      actions: [
        TextButton(
          onPressed: () {
            Navigator.of(dialogContext).pop(false);
          },
          child: Text(context.l10n.cancel),
        ),
        FilledButton(
          onPressed: () {
            Navigator.of(dialogContext).pop(true);
          },
          child: Text(context.l10n.revokeAll),
        ),
      ],
    );
  }
}
