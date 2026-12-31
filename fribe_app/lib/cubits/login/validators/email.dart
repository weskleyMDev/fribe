import 'package:formz/formz.dart';

/// Email validator options
enum EmailValidationError {
  ///
  empty,

  ///
  invalid,
}

/// Email validator class
final class Email extends FormzInput<String, EmailValidationError> {
  ///
  const new pure() : super.pure('');

  ///
  const new dirty([super.value = '']) : super.dirty();

  // static final _emailRegex = RegExp(r'^[\w.\-]+@([\w\-]+\.)+[a-zA-Z]{2,}$');
  static final _usernameRegex = RegExp(r'^[\w.\-]+$');

  @override
  EmailValidationError? validator(String value) {
    final username = value.trim();

    // if (value.isEmpty) {
    if (username.isEmpty) {
      return EmailValidationError.empty;
    }

    // if (!_emailRegex.hasMatch(value.trim())) {
    if (!_usernameRegex.hasMatch(username)) {
      return EmailValidationError.invalid;
    }

    return null;
  }
}
