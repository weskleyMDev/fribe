// cspell:ignore fribe
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:formz/formz.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:fribe_app/blocs/auth/validators/email.dart';
import 'package:fribe_app/blocs/auth/validators/password.dart';
import 'package:fribe_app/core/localization/localization_extension.dart';
import 'package:material_ui/material_ui.dart';

/// Login screen for authenticating existing users.
class LoginScreen extends StatefulWidget {
  ///
  const new({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _formKey = GlobalKey<FormState>();

  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();

  Email _email = const Email.pure();
  Password _password = const Password.pure();

  bool _obscurePassword = true;

  bool get _isFormValid {
    return Formz.validate([_email, _password]);
  }

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  void _onEmailChanged(String value) {
    setState(() {
      _email = Email.dirty(value);
    });
  }

  void _onPasswordChanged(String value) {
    setState(() {
      _password = Password.dirty(value);
    });
  }

  void _onLoginPressed() {
    setState(() {
      _email = Email.dirty(_emailController.text);
      _password = Password.dirty(_passwordController.text);
    });

    if (!_isFormValid) return;

    context.read<AuthBloc>().add(
      AuthLoginRequested(
        email: _email.value.toLowerCase().trim(),
        password: _password.value,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: BlocConsumer<AuthBloc, AuthState>(
        listener: (context, state) {
          if (state is AuthenticatedState) {
            // Navigation will be implemented using GoRouter.
            return;
          }
        },
        builder: (context, state) {
          final isLoading = state is AuthLoading;

          return Center(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(24),
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 400),
                child: Form(
                  key: _formKey,
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(
                        context.l10n.signIn,
                        textAlign: TextAlign.center,
                        style: const TextStyle(
                          fontSize: 28,
                          fontWeight: FontWeight.bold,
                        ),
                      ),

                      const SizedBox(height: 32),

                      TextFormField(
                        controller: _emailController,
                        enabled: !isLoading,
                        keyboardType: TextInputType.emailAddress,
                        autocorrect: false,
                        decoration: const InputDecoration(
                          labelText: 'E-mail',
                          border: OutlineInputBorder(),
                        ),
                        onChanged: _onEmailChanged,
                      ),

                      if (_email.displayError != null)
                        _buildError(_email.displayError!.name),

                      const SizedBox(height: 16),

                      TextFormField(
                        controller: _passwordController,
                        enabled: !isLoading,
                        obscureText: _obscurePassword,
                        decoration: InputDecoration(
                          labelText: context.l10n.password,
                          border: const OutlineInputBorder(),
                          suffixIcon: IconButton(
                            onPressed: () {
                              setState(() {
                                _obscurePassword = !_obscurePassword;
                              });
                            },
                            icon: Icon(
                              _obscurePassword
                                  ? Icons.visibility
                                  : Icons.visibility_off,
                            ),
                          ),
                        ),
                        onChanged: _onPasswordChanged,
                      ),

                      if (_password.displayError != null)
                        _buildError(_password.displayError!.name),

                      if (state is UnauthorizedState &&
                          state.message != null) ...[
                        const SizedBox(height: 16),
                        Text(
                          state.message!,
                          style: TextStyle(
                            color: Theme.of(context).colorScheme.error,
                          ),
                          textAlign: TextAlign.center,
                        ),
                      ],

                      const SizedBox(height: 24),

                      FilledButton(
                        onPressed: isLoading || !_isFormValid
                            ? null
                            : _onLoginPressed,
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
            ),
          );
        },
      ),
    );
  }

  Widget _buildError(String message) {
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
