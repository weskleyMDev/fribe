import 'package:formz/formz.dart';

/// Password validator options
enum PasswordValidationError {
  ///
  empty,

  ///
  tooShort,
}

/// Password validator class
final class Password extends FormzInput<String, PasswordValidationError> {
  ///
  const new pure() : super.pure('');

  ///
  const new dirty([super.value = '']) : super.dirty();

  @override
  PasswordValidationError? validator(String value) {
    if (value.isEmpty) {
      return PasswordValidationError.empty;
    }

    if (value.length < 8) {
      return PasswordValidationError.tooShort;
    }

    return null;
  }
}
