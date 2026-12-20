"""Demo app for flet-vibration-manager."""

import flet as ft
import flet_vibration_manager as fvm


async def main(page: ft.Page):
    page.title = "Vibration Manager Demo"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 24

    vibration = fvm.VibrationManager()
    status = ft.Text("Ready", size=16)
    capabilities_text = ft.Text(
        "Tap 'Capabilities' to inspect this device.",
        color=ft.Colors.ON_SURFACE_VARIANT,
    )

    async def report(label: str, result: fvm.VibrationResult) -> None:
        if result.is_success:
            status.value = f"{label}: success"
        else:
            message = f" - {result.message}" if result.message else ""
            status.value = f"{label}: {result.status.value}{message}"
        page.update()

    async def vibrate(e: ft.Event[ft.Button]) -> None:
        result = await vibration.vibrate(
            duration=ft.Duration(milliseconds=500),
            amplitude=200,
            usage=fvm.VibrationUsage.TOUCH,
        )
        await report("Vibrate 500 ms", result)

    async def heavy_haptic(e: ft.Event[ft.Button]) -> None:
        await report("Heavy haptic", await vibration.haptic(fvm.HapticType.HEAVY))

    async def warning_notification(e: ft.Event[ft.Button]) -> None:
        await report(
            "Warning notification",
            await vibration.notification(fvm.NotificationType.WARNING),
        )

    async def alarm_waveform(e: ft.Event[ft.Button]) -> None:
        result = await vibration.waveform(
            pattern=[0, 500, 300],
            amplitudes=[0, 255, 0],
            repeat=0,
            usage=fvm.VibrationUsage.ALARM,
        )
        await report("Repeating alarm waveform", result)

    async def cancel(e: ft.Event[ft.Button]) -> None:
        await report("Cancel", await vibration.cancel())

    async def show_capabilities(e: ft.Event[ft.Button]) -> None:
        caps = await vibration.capabilities()
        capabilities_text.value = (
            f"vibrator={caps.has_vibrator}, "
            f"amplitude={caps.supports_amplitude}, "
            f"haptics={caps.supports_haptics}, "
            f"waveform={caps.supports_waveform}"
        )
        page.update()

    page.add(
        ft.SafeArea(
            content=ft.Column(
                [
                    ft.Text("Vibration Manager", size=28, weight=ft.FontWeight.BOLD),
                    ft.Text(
                        "Wraps flutter_vibration_manager for real Android "
                        "Vibrator/VibratorManager vibration."
                    ),
                    ft.Row(
                        [
                            ft.Button(
                                "Vibrate 500 ms",
                                icon=ft.Icons.VIBRATION,
                                on_click=vibrate,
                            ),
                            ft.Button("Heavy haptic", on_click=heavy_haptic),
                            ft.Button(
                                "Warning notification",
                                on_click=warning_notification,
                            ),
                        ],
                        wrap=True,
                    ),
                    ft.Row(
                        [
                            ft.FilledButton(
                                "Repeating alarm waveform",
                                icon=ft.Icons.ALARM,
                                on_click=alarm_waveform,
                            ),
                            ft.Button("Cancel", on_click=cancel),
                            ft.Button(
                                "Capabilities",
                                on_click=show_capabilities,
                            ),
                        ],
                        wrap=True,
                    ),
                    ft.Divider(),
                    status,
                    capabilities_text,
                    ft.Text(
                        "The repeating alarm waveform keeps vibrating until "
                        "Cancel is pressed. On iOS, custom waveforms fall back "
                        "to a single system vibration.",
                        size=12,
                        color=ft.Colors.ON_SURFACE_VARIANT,
                    ),
                ],
                spacing=14,
                tight=True,
            )
        )
    )


if __name__ == "__main__":
    ft.run(main)
