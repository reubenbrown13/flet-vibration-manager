import 'dart:async';

import 'package:flet/flet.dart';
import 'package:flutter/foundation.dart' show debugPrint;
import 'package:flutter_vibration_manager/flutter_vibration_manager.dart';

/// Flet service bridging Python's ``VibrationManager`` control to
/// ``flutter_vibration_manager``.
class VibrationManagerService extends FletService {
  VibrationManagerService({required super.control});

  @override
  void init() {
    super.init();
    debugPrint("VibrationManagerService(${control.id}).init");
    control.addInvokeMethodListener(_invokeMethod);
  }

  @override
  void dispose() {
    debugPrint("VibrationManagerService(${control.id}).dispose");
    control.removeInvokeMethodListener(_invokeMethod);
    // A repeating waveform would otherwise keep vibrating after the page or
    // app closes. Cancellation is best-effort because dispose is synchronous.
    unawaited(_cancelOnDispose());
    super.dispose();
  }

  Future<dynamic> _invokeMethod(String name, dynamic args) {
    return invokeVibrationManagerMethod(name, args);
  }

  Future<void> _cancelOnDispose() async {
    try {
      await FlutterVibrationManager.cancel();
    } catch (e) {
      debugPrint("VibrationManagerService: cancel on dispose failed: $e");
    }
  }
}

/// Executes one method call received from Python.
///
/// Kept as a top-level function so it can be unit tested without constructing
/// a Flet control/backend.
Future<dynamic> invokeVibrationManagerMethod(String name, dynamic args) async {
  final arguments = args is Map ? args : const {};
  switch (name) {
    case "vibrate":
      return _runResult(() => FlutterVibrationManager.vibrate(
            duration: Duration(
              milliseconds: _intArg(
                arguments["duration"],
                "duration",
                fallback: 500,
              ),
            ),
            amplitude: _optionalIntArg(arguments["amplitude"], "amplitude"),
            usage: _enumArg(
              VibrationUsage.values,
              arguments["usage"],
              VibrationUsage.touch,
              "usage",
            ),
          ));
    case "haptic":
      return _runResult(() => FlutterVibrationManager.haptic(
            _enumArg(
              HapticType.values,
              arguments["type"],
              HapticType.medium,
              "type",
            ),
          ));
    case "notification":
      return _runResult(() => FlutterVibrationManager.notification(
            _enumArg(
              NotificationType.values,
              arguments["type"],
              NotificationType.success,
              "type",
            ),
          ));
    case "waveform":
      final pattern = _intListArg(arguments["pattern"], "pattern")
          .map((milliseconds) => Duration(milliseconds: milliseconds))
          .toList();
      return _runResult(() => FlutterVibrationManager.waveform(
            pattern: pattern,
            amplitudes: _optionalIntListArg(
              arguments["amplitudes"],
              "amplitudes",
            ),
            repeat: _intArg(arguments["repeat"], "repeat", fallback: -1),
            usage: _enumArg(
              VibrationUsage.values,
              arguments["usage"],
              VibrationUsage.touch,
              "usage",
            ),
          ));
    case "cancel":
      return _runResult(() => FlutterVibrationManager.cancel());
    case "is_supported":
      return FlutterVibrationManager.isSupported();
    case "has_vibrator":
      return FlutterVibrationManager.hasVibrator();
    case "has_amplitude_control":
      return FlutterVibrationManager.hasAmplitudeControl();
    case "capabilities":
      final capabilities = await FlutterVibrationManager.capabilities();
      return capabilities.toMap();
    default:
      throw Exception("Unknown VibrationManager method: $name");
  }
}

Future<Map<String, dynamic>> _runResult(
  Future<VibrationResult> Function() action,
) async {
  try {
    final result = await action();
    return result.toMap();
  } on ArgumentError catch (e) {
    return VibrationResult(
      status: VibrationStatus.invalidArguments,
      message: e.message?.toString() ?? e.toString(),
    ).toMap();
  } catch (e) {
    return VibrationResult(
      status: VibrationStatus.platformError,
      message: e.toString(),
    ).toMap();
  }
}

int _intArg(dynamic value, String name, {required int fallback}) {
  if (value == null) return fallback;
  return _toInt(value, name);
}

int? _optionalIntArg(dynamic value, String name) {
  if (value == null) return null;
  return _toInt(value, name);
}

int _toInt(dynamic value, String name) {
  if (value is int) return value;
  if (value is num) return value.toInt();
  throw ArgumentError.value(value, name, "must be an integer");
}

List<int> _intListArg(dynamic value, String name) {
  if (value is! List) {
    throw ArgumentError.value(value, name, "must be a list of integers");
  }
  return [
    for (var index = 0; index < value.length; index++)
      _toInt(value[index], "$name[$index]"),
  ];
}

List<int>? _optionalIntListArg(dynamic value, String name) {
  if (value == null) return null;
  return _intListArg(value, name);
}

T _enumArg<T extends Enum>(
  List<T> values,
  dynamic value,
  T fallback,
  String name,
) {
  if (value == null) return fallback;
  if (value is String) {
    for (final candidate in values) {
      if (candidate.name == value) return candidate;
    }
  }
  final choices = values.map((candidate) => candidate.name).join(", ");
  throw ArgumentError.value(
    value,
    name,
    "must be one of: $choices",
  );
}
