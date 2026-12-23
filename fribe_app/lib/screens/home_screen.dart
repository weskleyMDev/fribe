import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:fribe_app/blocs/auth/auth_bloc.dart';
import 'package:material_ui/material_ui.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<AuthBloc, AuthState>(
      builder: (context, state) {
        switch (state) {
          case AuthInitial():
          case AuthLoading():
            return Center(child: CircularProgressIndicator());
          case AuthenticatedState():
            return Center(child: Text(state.user.name));
          case UnauthorizedState():
            return Center(child: Text(state.message ?? 'Error'));
        }
      },
    );
  }
}
