part of 'login_cubit.dart';

/// The form state for the login screen.
final class LoginFormState extends Equatable {
  ///
  const new({
    this.email = const Email.pure(),
    this.password = const Password.pure(),
    this.isPasswordObscured = true,
  });

  /// The email entered in the login form.
  final Email email;

  /// The password entered in the login form.
  final Password password;

  /// Whether the password is currently obscured in the login form.
  final bool isPasswordObscured;

  /// Whether the email and password values in the form are valid.
  bool get isValid => Formz.validate([email, password]);

  /// Creates a copy of this state with the specified values replaced.
  LoginFormState copyWith({
    Email? email,
    Password? password,
    bool? isPasswordObscured,
  }) {
    return LoginFormState(
      email: email ?? this.email,
      password: password ?? this.password,
      isPasswordObscured: isPasswordObscured ?? this.isPasswordObscured,
    );
  }

  @override
  List<Object> get props => [email, password, isPasswordObscured];
}
