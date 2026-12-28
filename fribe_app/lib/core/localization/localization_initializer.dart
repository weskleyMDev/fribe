import 'package:fribe_app/core/di/injector.dart';
import 'package:fribe_app/core/localization/localization_extension.dart';
import 'package:material_ui/material_ui.dart';

/// Initializes and provides localization for the widget subtree.
final class LocalizationInitializer extends StatefulWidget {
  /// Creates a localization initializer.
  const new({required this.injector, required this.child, super.key});

  /// The dependency injector used to initialize localization.
  final Injector injector;

  /// The widget subtree below this initializer.
  final Widget child;

  @override
  State<LocalizationInitializer> createState() =>
      _LocalizationInitializerState();
}

final class _LocalizationInitializerState
    extends State<LocalizationInitializer> {
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();

    widget.injector.localizationService.l10n = context.l10n;
  }

  @override
  Widget build(BuildContext context) => widget.child;
}
