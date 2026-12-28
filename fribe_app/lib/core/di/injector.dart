import '../../services/auth_service.dart';
import '../storage/session_storage.dart';
import '../network/api_client.dart';

class Injector {
  late final SessionStorage storage;
  late final ApiClient apiClient;
  late final AuthService authService;

  Injector() {
    storage = SessionStorage();

    apiClient = ApiClient(storage: storage);

    authService = AuthService(apiClient: apiClient, storage: storage);
  }
}
