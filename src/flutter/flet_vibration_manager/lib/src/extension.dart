import 'package:flet/flet.dart';

import 'vibration_manager.dart';

class Extension extends FletExtension {
  @override
  FletService? createService(Control control) {
    switch (control.type) {
      case "VibrationManager":
        return VibrationManagerService(control: control);
      default:
        return null;
    }
  }
}
