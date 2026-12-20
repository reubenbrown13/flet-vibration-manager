# flet-vibration-manager

** DISCLAIMER - this was written using OpenCode + DeepSeak v4.1 Flash LLM **

A Flet library that bundles the Flutter plugin
[`flutter_vibration_manager`](https://pub.dev/packages/flutter_vibration_manager)
(`1.0.0`) and exposes it as a Flet `Service` called `VibrationManager`.

Unlike `flet.HapticFeedback` (which calls Android's short, best-effort
`View.performHapticFeedback` UI ticks), this package uses the real Android
`Vibrator` / `VibratorManager` APIs through `flutter_vibration_manager`. It
supports sustained vibration, repeating waveforms, amplitude, semantic usage
attributes (such as `ALARM`), and hardware capability detection.

## Features

- One-shot vibration with duration and optional amplitude (`vibrate`).
- Haptic feedback styles: light, medium, heavy, rigid, soft, selection (`haptic`).
- Notification patterns: success, warning, error (`notification`).
- Custom waveforms with amplitudes and repeating patterns (`waveform`).
- Cancel active or repeating vibration (`cancel`).
- Capability checks: `is_supported`, `has_vibrator`,
  `has_amplitude_control`, `capabilities`.

## Installation

From a local checkout, add the package to your Flet app's `pyproject.toml`.
Flet supports developing against a local Flet extension with
`[tool.flet.dev_packages]`:

```toml
[project]
dependencies = [
    "flet>=1.1.4,<2.0.0",
    "flet-vibration-manager",
]

[tool.flet.dev_packages]
flet-vibration-manager = "../flet-vibration-manager"

[tool.uv.sources]
flet-vibration-manager = { path = "../flet-vibration-manager", editable = true }
```

For local development you can also install it editable with
`pip install -e /path/to/flet-vibration-manager` or `uv add --editable`.

When building, `flet build` detects the bundled `flutter/flet_vibration_manager`
extension inside the installed wheel and adds it to the generated Flutter
project automatically. No extra Flet configuration is required.

> **Android permission:** `flutter_vibration_manager`'s Android manifest
> declares `android.permission.VIBRATE`, so it is merged into the app
> automatically; no runtime permission prompt is needed. The plugin's Android
> module requires `minSdk >= 24`. If your Flet project uses a lower default,
> set `min_sdk_version = 24` (or higher) under `[tool.flet.android]`.
>
> The underlying plugin supports Android and iOS. On iOS, custom waveforms fall
> back to a single system vibration. On desktop/web, capability checks report no
> vibrator and operations return a non-success `VibrationResult`.

## Usage

```python
import flet as ft
import flet_vibration_manager as fvm


async def main(page: ft.Page):
    vibration = fvm.VibrationManager()

    async def start_alarm(e: ft.Event[ft.Button]):
        result = await vibration.waveform(
            pattern=[0, 500, 300],      # ms: wait 0, vibrate 500, pause 300
            amplitudes=[0, 255, 0],     # 0-255 per pattern entry
            repeat=0,                   # loop from index 0 until cancel()
            usage=fvm.VibrationUsage.ALARM,
        )
        status.value = (
            "Alarm vibration started"
            if result.is_success
            else f"Failed: {result.status.value} ({result.message})"
        )
        page.update()

    async def stop(e: ft.Event[ft.Button]):
        result = await vibration.cancel()
        status.value = "Stopped" if result.is_success else result.status.value
        page.update()

    status = ft.Text("Ready")
    page.add(
        ft.Button("Start repeating alarm vibration", on_click=start_alarm),
        ft.Button("Stop", on_click=stop),
        status,
    )


ft.run(main)
```

### More examples

```python
import flet as ft
import flet_vibration_manager as fvm

vibration = fvm.VibrationManager()

# One-shot vibration: 300 ms at half amplitude
await vibration.vibrate(
    duration=ft.Duration(milliseconds=300),
    amplitude=128,
    usage=fvm.VibrationUsage.NOTIFICATION,
)

# Short haptic feedback
await vibration.haptic(fvm.HapticType.HEAVY)

# Predefined notification pattern
await vibration.notification(fvm.NotificationType.WARNING)

# Capability detection
caps = await vibration.capabilities()
if caps.has_vibrator:
    print(
        f"amplitude={caps.supports_amplitude}, "
        f"haptics={caps.supports_haptics}, "
        f"waveforms={caps.supports_waveform}"
    )
```

See [`examples/vibration_demo`](examples/vibration_demo/src/main.py) for a
complete app with buttons for each operation.

## API

All methods are `async` and are called on a `VibrationManager` service that is
attached to a Flet page.

| Method | Returns | Notes |
| --- | --- | --- |
| `vibrate(duration=500, amplitude=None, usage=TOUCH)` | `VibrationResult` | `duration` accepts `flet.Duration` or integer milliseconds. `amplitude` is 1-255. |
| `haptic(type=HapticType.MEDIUM)` | `VibrationResult` | `HapticType`: `LIGHT`, `MEDIUM`, `HEAVY`, `RIGID`, `SOFT`, `SELECTION`. |
| `notification(type=NotificationType.SUCCESS)` | `VibrationResult` | `NotificationType`: `SUCCESS`, `WARNING`, `ERROR`. |
| `waveform(pattern, amplitudes=None, repeat=-1, usage=TOUCH)` | `VibrationResult` | Pattern entries are `flet.Duration` or ms ints (>= 0). `amplitudes` must match the pattern length (0-255). `repeat=-1` plays once; any pattern index loops from there. |
| `cancel()` | `VibrationResult` | Stops active/repeating vibration. Also called best-effort when the service is disposed. |
| `is_supported()` | `bool` | Whether vibration is supported on the platform. |
| `has_vibrator()` | `bool` | Whether the device has a vibrator motor. |
| `has_amplitude_control()` | `bool` | Whether variable amplitude is supported. |
| `capabilities()` | `VibrationCapabilities` | Fields: `has_vibrator`, `supports_amplitude`, `supports_haptics`, `supports_waveform`. |

Enums also accept their string values (for example `"alarm"` in place of
`VibrationUsage.ALARM`).

`VibrationResult` has `status` (`VibrationStatus`), `message`, and `is_success`.
`VibrationStatus` values mirror the plugin: `success`, `unsupported`,
`unavailable`, `invalidArguments`, `permissionDenied`, `platformError`.

Invalid Python arguments (for example a non-positive duration, an amplitude out
of range, or mismatched waveform lists) raise `ValueError` / `TypeError` before
anything is sent to the device.

## Package layout

```text
flet-vibration-manager/
├── pyproject.toml
├── src/
│   ├── flet_vibration_manager/          # Python Flet service
│   └── flutter/flet_vibration_manager/  # Bundled Flutter extension
│       ├── pubspec.yaml                 # depends on flutter_vibration_manager ^1.0.0
│       └── lib/
│           ├── flet_vibration_manager.dart
│           └── src/{extension,vibration_manager}.dart
├── examples/vibration_demo/
└── tests/
```

## Development

Python tests use only the standard library:

```bash
uv sync
uv run python -m unittest discover -s tests -v
```

Dart extension tests and analysis:

```bash
cd src/flutter/flet_vibration_manager
flutter pub get
flutter analyze
flutter test
```

Run the example app:

```bash
cd examples/vibration_demo
uv run flet run
```

Build an Android APK from the example:

```bash
cd examples/vibration_demo
uv run flet build apk
```

## License

This package is MIT licensed. The bundled dependency
`flutter_vibration_manager` is MIT licensed by AppifyHaven.
