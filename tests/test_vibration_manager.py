"""Unit tests for the Python side of flet-vibration-manager."""

from __future__ import annotations

import unittest
from typing import Any

import flet as ft

import flet_vibration_manager as fvm


class VibrationManagerTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self.manager = fvm.VibrationManager()
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.responses: dict[str, Any] = {
            "vibrate": {"status": "success"},
            "haptic": {"status": "success"},
            "notification": {"status": "success"},
            "waveform": {"status": "success"},
            "cancel": {"status": "success"},
            "is_supported": True,
            "has_vibrator": True,
            "has_amplitude_control": True,
            "capabilities": {
                "hasVibrator": True,
                "supportsAmplitude": True,
                "supportsHaptics": True,
                "supportsWaveform": True,
            },
        }

        async def fake_invoke(
            method_name: str,
            arguments: dict[str, Any] | None = None,
            timeout: float | None = None,
        ) -> Any:
            self.calls.append((method_name, dict(arguments or {})))
            return self.responses.get(method_name)

        self.manager._invoke_method = fake_invoke

    async def test_vibrate_sends_duration_amplitude_and_usage(self) -> None:
        result = await self.manager.vibrate(
            duration=ft.Duration(milliseconds=250),
            amplitude=128,
            usage=fvm.VibrationUsage.ALARM,
        )

        self.assertTrue(result.is_success)
        self.assertEqual(
            self.calls,
            [
                (
                    "vibrate",
                    {"duration": 250, "amplitude": 128, "usage": "alarm"},
                )
            ],
        )

    async def test_vibrate_defaults_and_integer_duration(self) -> None:
        result = await self.manager.vibrate(300)

        self.assertTrue(result.is_success)
        self.assertEqual(
            self.calls[-1],
            ("vibrate", {"duration": 300, "amplitude": None, "usage": "touch"}),
        )

    async def test_vibrate_accepts_string_enum_values(self) -> None:
        await self.manager.vibrate(100, usage="notification")

        self.assertEqual(self.calls[-1][1]["usage"], "notification")

    async def test_vibrate_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(ValueError):
            await self.manager.vibrate(0)
        with self.assertRaises(ValueError):
            await self.manager.vibrate(ft.Duration(milliseconds=-1))
        with self.assertRaises(TypeError):
            await self.manager.vibrate(True)
        with self.assertRaises(TypeError):
            await self.manager.vibrate("500")
        with self.assertRaises(ValueError):
            await self.manager.vibrate(100, amplitude=0)
        with self.assertRaises(ValueError):
            await self.manager.vibrate(100, amplitude=256)
        with self.assertRaises(TypeError):
            await self.manager.vibrate(100, amplitude=True)
        with self.assertRaises(ValueError):
            await self.manager.vibrate(100, usage="bogus")
        self.assertEqual(self.calls, [])

    async def test_haptic_and_notification(self) -> None:
        await self.manager.haptic(fvm.HapticType.HEAVY)
        await self.manager.notification(fvm.NotificationType.WARNING)

        self.assertEqual(
            self.calls,
            [
                ("haptic", {"type": "heavy"}),
                ("notification", {"type": "warning"}),
            ],
        )

    async def test_waveform_converts_durations_and_validates(self) -> None:
        result = await self.manager.waveform(
            pattern=[0, ft.Duration(milliseconds=400), 200],
            amplitudes=[0, 255, 0],
            repeat=0,
            usage=fvm.VibrationUsage.ALARM,
        )

        self.assertTrue(result.is_success)
        self.assertEqual(
            self.calls,
            [
                (
                    "waveform",
                    {
                        "pattern": [0, 400, 200],
                        "amplitudes": [0, 255, 0],
                        "repeat": 0,
                        "usage": "alarm",
                    },
                )
            ],
        )

    async def test_waveform_defaults(self) -> None:
        result = await self.manager.waveform([0, 100])

        self.assertTrue(result.is_success)
        self.assertEqual(
            self.calls[-1],
            (
                "waveform",
                {
                    "pattern": [0, 100],
                    "amplitudes": None,
                    "repeat": -1,
                    "usage": "touch",
                },
            ),
        )

    async def test_waveform_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(ValueError):
            await self.manager.waveform([])
        with self.assertRaises(ValueError):
            await self.manager.waveform([0, -1])
        with self.assertRaises(ValueError):
            await self.manager.waveform([0, 100], amplitudes=[0])
        with self.assertRaises(ValueError):
            await self.manager.waveform([0, 100], amplitudes=[0, 300])
        with self.assertRaises(TypeError):
            await self.manager.waveform([0, 100], amplitudes=[0, True])
        with self.assertRaises(ValueError):
            await self.manager.waveform([0, 100], repeat=2)
        with self.assertRaises(ValueError):
            await self.manager.waveform([0, 100], repeat=-2)
        with self.assertRaises(TypeError):
            await self.manager.waveform([0, 100], repeat=True)
        with self.assertRaises(TypeError):
            await self.manager.waveform("0100")
        self.assertEqual(self.calls, [])

    async def test_cancel_and_capability_queries(self) -> None:
        self.assertTrue((await self.manager.cancel()).is_success)
        self.assertTrue(await self.manager.is_supported())
        self.assertTrue(await self.manager.has_vibrator())
        self.assertTrue(await self.manager.has_amplitude_control())
        caps = await self.manager.capabilities()

        self.assertEqual(
            caps,
            fvm.VibrationCapabilities(
                has_vibrator=True,
                supports_amplitude=True,
                supports_haptics=True,
                supports_waveform=True,
            ),
        )
        self.assertEqual(
            [method for method, _ in self.calls],
            [
                "cancel",
                "is_supported",
                "has_vibrator",
                "has_amplitude_control",
                "capabilities",
            ],
        )

    async def test_result_parsing(self) -> None:
        self.responses["vibrate"] = {
            "status": "unsupported",
            "message": "No vibrator",
        }
        result = await self.manager.vibrate(100)
        self.assertFalse(result.is_success)
        self.assertIs(result.status, fvm.VibrationStatus.UNSUPPORTED)
        self.assertEqual(result.message, "No vibrator")

        self.responses["vibrate"] = {"status": "somethingNew"}
        result = await self.manager.vibrate(100)
        self.assertIs(result.status, fvm.VibrationStatus.PLATFORM_ERROR)

        self.responses["vibrate"] = None
        result = await self.manager.vibrate(100)
        self.assertIs(result.status, fvm.VibrationStatus.PLATFORM_ERROR)
        self.assertIsNotNone(result.message)

    async def test_capabilities_accept_snake_case_and_defaults(self) -> None:
        self.responses["capabilities"] = {
            "has_vibrator": True,
            "supports_waveform": True,
        }
        caps = await self.manager.capabilities()
        self.assertTrue(caps.has_vibrator)
        self.assertFalse(caps.supports_amplitude)
        self.assertFalse(caps.supports_haptics)
        self.assertTrue(caps.supports_waveform)

        self.responses["capabilities"] = None
        caps = await self.manager.capabilities()
        self.assertEqual(caps, fvm.VibrationCapabilities())


if __name__ == "__main__":
    unittest.main()
