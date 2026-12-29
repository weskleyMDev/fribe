import 'dart:ui';

import 'package:fribe_app/core/config/app_settings.dart';
import 'package:fribe_app/core/localization/generated/app_localizations.dart';
import 'package:fribe_app/core/localization/localization_service.dart';
import 'package:fribe_app/core/network/api_client.dart';
import 'package:fribe_app/core/storage/session_storage.dart';
import 'package:fribe_app/services/auth_service.dart';
import 'package:fribe_app/services/category_service.dart';
import 'package:fribe_app/services/product_service.dart';

/// Provides the application's shared service dependencies.
final class Injector {
  /// Creates an injector and initializes its dependencies.
  new({required AppSettings settings}) {
    storage = SessionStorage();

    localizationService = LocalizationService(lookupS(const Locale('pt')));

    apiClient = ApiClient(localizationService, settings, storage: storage);

    authService = AuthService(apiClient: apiClient, storage: storage);

    categoryService = CategoryService(apiClient: apiClient);

    productService = ProductService(apiClient: apiClient);
  }

  /// Stores the current user session.
  late final SessionStorage storage;

  /// Provides access to localized application strings.
  late final LocalizationService localizationService;

  /// Provides access to the application's API.
  late final ApiClient apiClient;

  /// Handles authentication operations.
  late final AuthService authService;

  /// Provides access to category operations.
  late final CategoryService categoryService;

  /// Provides access to product operations.
  late final ProductService productService;
}
