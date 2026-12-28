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

  static final _emailRegex = RegExp(r'^[\w.\-]+@([\w\-]+\.)+[a-zA-Z]{2,}$');

  @override
  EmailValidationError? validator(String value) {
    if (value.isEmpty) {
      return EmailValidationError.empty;
    }

    if (!_emailRegex.hasMatch(value.trim())) {
      return EmailValidationError.invalid;
    }

    return null;
  }
}
