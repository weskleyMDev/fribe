import 'package:equatable/equatable.dart';

final class LoginSuccessResponse extends Equatable {
  final String csrfToken;

  const LoginSuccessResponse({required this.csrfToken});

  factory LoginSuccessResponse.fromJson(Map<String, dynamic> response) =>
      LoginSuccessResponse(csrfToken: response['csrf_token'] as String);

  @override
  List<Object?> get props => [csrfToken];
}
