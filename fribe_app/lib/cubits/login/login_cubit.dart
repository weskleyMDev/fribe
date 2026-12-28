import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:formz/formz.dart';
import 'package:fribe_app/cubits/login/validators/email.dart';
import 'package:fribe_app/cubits/login/validators/password.dart';

part 'login_state.dart';

/// Manages the login form state and validation.
final class LoginFormCubit extends Cubit<LoginFormState> {
  ///
  new() : super(const LoginFormState());

  /// Updates the email field with a dirty validation state.
  void emailChanged(String value) =>
      emit(state.copyWith(email: Email.dirty(value)));

  /// Updates the password field with a dirty validation state.
  void passwordChanged(String value) =>
      emit(state.copyWith(password: Password.dirty(value)));

  /// Toggles whether the password is visible in the login form.
  void togglePasswordVisibility() =>
      emit(state.copyWith(isPasswordObscured: !state.isPasswordObscured));

  /// Validates the email and password fields.
  void validate() => emit(
    state.copyWith(
      email: Email.dirty(state.email.value),
      password: Password.dirty(state.password.value),
    ),
  );
}
