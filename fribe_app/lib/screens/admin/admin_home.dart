import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/core/localization/localization_extension.dart';
import 'package:material_ui/material_ui.dart';

import '../../blocs/auth/auth_bloc.dart';
import '../../widgets/auth/auth_listener.dart';

class AdminHomeScreen extends StatelessWidget {
  const AdminHomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return AuthListener(
      child: BlocBuilder<AuthBloc, AuthState>(
        builder: (context, state) {
          final user = state.user;

          if (user != null) {
            return Scaffold(
              appBar: AppBar(
                title: const Text('Admin'),
                actions: [
                  Builder(
                    builder: (context) {
                      final isLoggingOut = state is AuthLoggingOut;
                      final isRevokingAll = state is AuthRevokingAllSessions;

                      final isAuthOperationInProgress =
                          isLoggingOut || isRevokingAll;

                      return Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          IconButton(
                            tooltip: 'Sair',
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
                                    child: CircularProgressIndicator(
                                      strokeWidth: 2,
                                    ),
                                  )
                                : const Icon(Icons.logout),
                          ),
                          PopupMenuButton<String>(
                            enabled: !isAuthOperationInProgress,
                            tooltip: 'Mais opções',
                            onSelected: (value) async {
                              if (value == 'revoke_all') {
                                final confirmed = await showDialog<bool>(
                                  context: context,
                                  builder: (dialogContext) {
                                    return AlertDialog(
                                      title: const Text(
                                        'Revogar todas as sessões?',
                                      ),
                                      content: const Text(
                                        'Todas as sessões ativas serão encerradas, '
                                        'inclusive esta. Será necessário fazer login '
                                        'novamente.',
                                      ),
                                      actions: [
                                        TextButton(
                                          onPressed: () {
                                            Navigator.of(dialogContext)
                                                .pop(false);
                                          },
                                          child: const Text('Cancelar'),
                                        ),
                                        FilledButton(
                                          onPressed: () {
                                            Navigator.of(dialogContext)
                                                .pop(true);
                                          },
                                          child: const Text('Revogar todas'),
                                        ),
                                      ],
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
                              const PopupMenuItem<String>(
                                value: 'revoke_all',
                                child: Row(
                                  children: [
                                    Icon(Icons.security, color: Colors.red),
                                    SizedBox(width: 12),
                                    Text('Revogar todas as sessões'),
                                  ],
                                ),
                              ),
                            ],
                            icon: isRevokingAll
                                ? const SizedBox(
                                    width: 20,
                                    height: 20,
                                    child: CircularProgressIndicator(
                                      strokeWidth: 2,
                                    ),
                                  )
                                : const Icon(Icons.more_vert),
                          ),
                        ],
                      );
                    },
                  ),
                ],
              ),
              body: Center(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      context.l10n.welcomeUser(user.name),
                      style: Theme.of(context).textTheme.headlineSmall,
                    ),
                    const SizedBox(height: 8),
                    Text('Role: ${user.role.name}'),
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
