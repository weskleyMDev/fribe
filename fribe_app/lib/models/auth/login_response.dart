import 'package:equatable/equatable.dart';

/// A successful login response containing the CSRF token.
final class LoginSuccessResponse extends Equatable {
  /// Creates a successful login response.
  const new({required this.csrfToken});

  /// Creates a login response from JSON data.
  factory fromJson(Map<String, dynamic> response) =>
      LoginSuccessResponse(csrfToken: response['csrf_token'] as String);

  /// The CSRF token issued by the server.
  final String csrfToken;

  @override
  List<Object?> get props => [csrfToken];
}
