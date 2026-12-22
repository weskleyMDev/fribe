import 'package:formz/formz.dart';

enum EmailValidationError {
  empty, invalid
}

final class Email extends FormzInput<String, EmailValidationError> {
  const Email.pure() : super.pure('');
  const Email.dirty([super.value = '']) : super.dirty();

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