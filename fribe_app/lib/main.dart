import 'package:material_ui/material_ui.dart';

import 'core/network/api_client.dart';
import 'core/storage/session_storage.dart';
import 'screens/home_screen.dart';
import 'services/auth_service.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();

  final storage = SessionStorage();
  final api = ApiClient(storage);

  final authService = AuthService(
    api: api,
    storage: storage,
  );

  runApp(
    FribeApp(authService: authService),
  );
}

class FribeApp extends StatelessWidget {
  final AuthService authService;

  const FribeApp({
    super.key,
    required this.authService,
  });

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Fribe App',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: Colors.blue,
        ),
        useMaterial3: true,
      ),
      home: HomeScreen(
        authService: authService,
      ),
    );
  }
}
