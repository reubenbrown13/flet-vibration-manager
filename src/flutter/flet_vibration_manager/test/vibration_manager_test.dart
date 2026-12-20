import 'package:flet_vibration_manager/src/vibration_manager.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_vibration_manager/flutter_vibration_manager.dart';
import 'package:flutter_vibration_manager/flutter_vibration_manager_platform_interface.dart';

class _FakeVibrationPlatform extends FlutterVibrationManagerPlatform {
  final List<String> calls = [];

  Duration? lastDuration;
  int? lastAmplitude;
  VibrationUsage? lastUsage;
  List<Duration>? lastPattern;
  List<int>? lastAmplitudes;
  int? lastRepeat;
  HapticType? lastHapticType;
  NotificationType? lastNotificationType;

  VibrationResult result = const VibrationResult(
    status: VibrationStatus.success,
  );
  VibrationCapabilities capabilitiesResult = const VibrationCapabilities(
    hasVibrator: true,
    supportsAmplitude: true,
    supportsHaptics: true,
    supportsWaveform: true,
  );
  Object? error;

  @override
  Future<VibrationResult> vibrate({
    required Duration duration,
    int? amplitude,
    required VibrationUsage usage,
  }) async {
    calls.add("vibrate");
    lastDuration = duration;
    lastAmplitude = amplitude;
    lastUsage = usage;
    if (error != null) throw error!;
    return result;
  }

  @override
  Future<VibrationResult> haptic(HapticType type) async {
    calls.add("haptic");
    lastHapticType = type;
    if (error != null) throw error!;
    return result;
  }

  @override
  Future<VibrationResult> notification(NotificationType type) async {
    calls.add("notification");
    lastNotificationType = type;
    if (error != null) throw error!;
    return result;
  }

  @override
  Future<VibrationResult> waveform({
    required List<Duration> pattern,
    List<int>? amplitudes,
    required int repeat,
    required VibrationUsage usage,
  }) async {
    calls.add("waveform");
    lastPattern = pattern;
    lastAmplitudes = amplitudes;
    lastRepeat = repeat;
    lastUsage = usage;
    if (error != null) throw error!;
    return result;
  }

  @override
  Future<VibrationResult> cancel() async {
    calls.add("cancel");
    if (error != null) throw error!;
    return result;
  }

  @override
  Future<bool> isSupported() async {
    calls.add("isSupported");
    return true;
  }

  @override
  Future<bool> hasVibrator() async {
    calls.add("hasVibrator");
    return true;
  }

  @override
  Future<bool> hasAmplitudeControl() async {
    calls.add("hasAmplitudeControl");
    return true;
  }

  @override
  Future<VibrationCapabilities> capabilities() async {
    calls.add("capabilities");
    return capabilitiesResult;
  }
}

void main() {
  late _FakeVibrationPlatform fake;

  setUp(() {
    fake = _FakeVibrationPlatform();
    FlutterVibrationManagerPlatform.instance = fake;
  });

  test('vibrate forwards converted arguments and returns result map', () async {
    final result = await invokeVibrationManagerMethod("vibrate", {
      "duration": 300,
      "amplitude": 200,
      "usage": "alarm",
    });

    expect(result, {"status": "success", "message": null});
    expect(fake.calls, ["vibrate"]);
    expect(fake.lastDuration, const Duration(milliseconds: 300));
    expect(fake.lastAmplitude, 200);
    expect(fake.lastUsage, VibrationUsage.alarm);
  });

  test('vibrate defaults missing optional arguments', () async {
    await invokeVibrationManagerMethod("vibrate", {});

    expect(fake.lastDuration, const Duration(milliseconds: 500));
    expect(fake.lastAmplitude, isNull);
    expect(fake.lastUsage, VibrationUsage.touch);
  });

  test('haptic and notification map enum names', () async {
    await invokeVibrationManagerMethod("haptic", {"type": "heavy"});
    await invokeVibrationManagerMethod("notification", {"type": "warning"});

    expect(fake.lastHapticType, HapticType.heavy);
    expect(fake.lastNotificationType, NotificationType.warning);
  });

  test('waveform converts pattern and amplitudes', () async {
    await invokeVibrationManagerMethod("waveform", {
      "pattern": [0, 500, 300],
      "amplitudes": [0, 255, 0],
      "repeat": 0,
      "usage": "alarm",
    });

    expect(
      fake.lastPattern,
      const [
        Duration(milliseconds: 0),
        Duration(milliseconds: 500),
        Duration(milliseconds: 300),
      ],
    );
    expect(fake.lastAmplitudes, [0, 255, 0]);
    expect(fake.lastRepeat, 0);
    expect(fake.lastUsage, VibrationUsage.alarm);
  });

  test('cancel and capability methods delegate to plugin', () async {
    final cancelResult = await invokeVibrationManagerMethod("cancel", {});
    expect(cancelResult, {"status": "success", "message": null});
    expect(await invokeVibrationManagerMethod("is_supported", {}), isTrue);
    expect(await invokeVibrationManagerMethod("has_vibrator", {}), isTrue);
    expect(
      await invokeVibrationManagerMethod("has_amplitude_control", {}),
      isTrue,
    );
    expect(await invokeVibrationManagerMethod("capabilities", {}), {
      "hasVibrator": true,
      "supportsAmplitude": true,
      "supportsHaptics": true,
      "supportsWaveform": true,
    });
  });

  test('plugin ArgumentError becomes invalidArguments result', () async {
    final result = await invokeVibrationManagerMethod("waveform", {
      "pattern": [0, 100],
      "repeat": 5,
    });

    expect(result["status"], "invalidArguments");
    expect(result["message"], contains("Repeat index (5) is out of bounds"));
    expect(fake.calls, isEmpty);
  });

  test('unexpected plugin error becomes platformError result', () async {
    fake.error = StateError("vibrator exploded");

    final result = await invokeVibrationManagerMethod("cancel", {});

    expect(result["status"], "platformError");
    expect(result["message"], contains("vibrator exploded"));
  });

  test('invalid argument types become invalidArguments result', () async {
    final result = await invokeVibrationManagerMethod("vibrate", {
      "duration": "not-a-number",
    });

    expect(result["status"], "invalidArguments");
    expect(fake.calls, isEmpty);
  });

  test('unknown method throws', () async {
    expect(
      () => invokeVibrationManagerMethod("unknown", {}),
      throwsException,
    );
  });
}
