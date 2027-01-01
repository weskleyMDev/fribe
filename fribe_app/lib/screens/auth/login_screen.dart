import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/core/localization/localization_extension.dart';
import 'package:fribe_app/cubits/login/login_cubit.dart';
import 'package:material_ui/material_ui.dart';

/// Login screen for authenticating existing users.
final class LoginScreen extends StatefulWidget {
  ///
  const new({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _emailFocus = FocusNode();
  final _passwordFocus = FocusNode();

  @override
  void dispose() {
    _emailFocus.dispose();
    _passwordFocus.dispose();
    super.dispose();
  }

  void _onLoginPressed(BuildContext context) {
    final formCubit = context.read<LoginFormCubit>()..validate();

    final formState = formCubit.state;

    if (!formState.isValid) return;

    context.read<AuthBloc>().add(
      AuthLoginRequested(
        email: '${formState.email.value.toLowerCase().trim()}@fribe.com',
        password: formState.password.value,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: BlocConsumer<AuthBloc, AuthState>(
        listener: (context, authState) {
          if (authState is AuthenticatedState) {
            // Navigation with GoRouter.
            return;
          }
        },
        builder: (context, authState) {
          final isLoading = authState is AuthLoading;

          return BlocBuilder<LoginFormCubit, LoginFormState>(
            builder: (context, formState) {
              final formCubit = context.read<LoginFormCubit>();
              return Center(
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 24),
                  child: Form(
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        Text(
                          context.l10n.appName,
                          textAlign: TextAlign.center,
                          style: const TextStyle(
                            fontSize: 28,
                            fontWeight: FontWeight.bold,
                          ),
                        ),

                        const SizedBox(height: 32),

                        TextFormField(
                          enabled: !isLoading,
                          focusNode: _emailFocus,
                          keyboardType: TextInputType.emailAddress,
                          textInputAction: TextInputAction.next,
                          autocorrect: false,
                          decoration: const InputDecoration(
                            labelText: 'E-mail',
                            suffixText: '@fribe.com',
                            border: OutlineInputBorder(),
                          ),
                          onChanged: formCubit.emailChanged,
                          onFieldSubmitted: (_) =>
                              _passwordFocus.requestFocus(),
                        ),

                        if (formState.email.displayError != null)
                          _buildError(
                            context,
                            formState.email.displayError!.name,
                          ),

                        const SizedBox(height: 16),

                        TextFormField(
                          enabled: !isLoading,
                          focusNode: _passwordFocus,
                          obscureText: formState.isPasswordObscured,
                          textInputAction: TextInputAction.done,
                          decoration: InputDecoration(
                            labelText: context.l10n.password,
                            border: const OutlineInputBorder(),
                            suffixIcon: IconButton(
                              onPressed: formCubit.togglePasswordVisibility,
                              icon: Icon(
                                formState.isPasswordObscured
                                    ? Icons.visibility
                                    : Icons.visibility_off,
                              ),
                            ),
                          ),
                          onChanged: formCubit.passwordChanged,
                          onFieldSubmitted: (_) {
                            if (!isLoading) {
                              _onLoginPressed(context);
                            }
                          },
                        ),

                        if (formState.password.displayError != null)
                          _buildError(
                            context,
                            formState.password.displayError!.name,
                          ),

                        if (authState is UnauthorizedState &&
                            authState.message != null) ...[
                          const SizedBox(height: 16),
                          Text(
                            authState.message!,
                            style: TextStyle(
                              color: Theme.of(context).colorScheme.error,
                            ),
                            textAlign: TextAlign.center,
                          ),
                        ],

                        const SizedBox(height: 24),

                        FilledButton(
                          onPressed: isLoading || !formState.isValid
                              ? null
                              : () => _onLoginPressed(context),
                          child: isLoading
                              ? const SizedBox(
                                  width: 20,
                                  height: 20,
                                  child: CircularProgressIndicator(
                                    strokeWidth: 2,
                                  ),
                                )
                              : Text(context.l10n.signIn),
                        ),
                      ],
                    ),
                  ),
                ),
              );
            },
          );
        },
      ),
    );
  }

  Widget _buildError(BuildContext context, String message) {
    return Padding(
      padding: const EdgeInsets.only(left: 12, top: 6),
      child: Text(
        message,
        style: TextStyle(
          color: Theme.of(context).colorScheme.error,
          fontSize: 12,
        ),
      ),
    );
  }
}
