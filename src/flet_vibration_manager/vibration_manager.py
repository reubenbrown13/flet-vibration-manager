"""Flet service exposing the ``flutter_vibration_manager`` plugin."""

from collections.abc import Mapping, Sequence
from enum import Enum
from typing import Any, TypeVar

import flet as ft

from .enums import HapticType, NotificationType, VibrationUsage
from .models import VibrationCapabilities, VibrationResult

__all__ = ["VibrationManager"]

_E = TypeVar("_E", bound=Enum)
_DEFAULT_DURATION_MS = 500
_MAX_AMPLITUDE = 255


def _enum_value(value: Any, enum_type: type[_E], field_name: str) -> str:
    if isinstance(value, enum_type):
        return value.value
    if isinstance(value, str):
        for member in enum_type:
            if member.value == value:
                return member.value
    choices = ", ".join(repr(member.value) for member in enum_type)
    raise ValueError(
        f"{field_name} must be one of {choices} or a {enum_type.__name__}, "
        f"got {value!r}"
    )


def _duration_ms(value: Any, field_name: str, *, allow_zero: bool) -> int:
    if isinstance(value, bool):
        raise TypeError(
            f"{field_name} must be an int (milliseconds) or flet.Duration, "
            f"got bool"
        )
    if isinstance(value, ft.Duration):
        milliseconds = value.in_milliseconds
    elif isinstance(value, int):
        milliseconds = value
    else:
        raise TypeError(
            f"{field_name} must be an int (milliseconds) or flet.Duration, "
            f"got {type(value).__name__}"
        )
    if milliseconds < 0 or (milliseconds == 0 and not allow_zero):
        requirement = "non-negative" if allow_zero else "greater than 0"
        raise ValueError(
            f"{field_name} must be {requirement} milliseconds, got {milliseconds}"
        )
    return milliseconds


def _amplitude(value: Any, field_name: str, *, allow_zero: bool) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{field_name} must be an int, got {type(value).__name__}")
    minimum = 0 if allow_zero else 1
    if not minimum <= value <= _MAX_AMPLITUDE:
        raise ValueError(
            f"{field_name} must be between {minimum} and {_MAX_AMPLITUDE}, "
            f"got {value}"
        )
    return value


@ft.control("VibrationManager")
class VibrationManager(ft.Service):
    """Control device vibration, haptics, and waveforms from Flet.

    This service wraps the Flutter
    [`flutter_vibration_manager`](https://pub.dev/packages/flutter_vibration_manager)
    plugin. On Android it uses the real ``Vibrator``/``VibratorManager`` APIs
    rather than UI haptic ticks, so it can drive sustained alarm and timer
    vibration with a repeating waveform.

    Add the service to the page (as a control) before calling its methods; it
    registers itself automatically when constructed inside a Flet page context.
    The service cancels any ongoing vibration when it is disposed.

    Example:
        ```python
        import flet as ft
        import flet_vibration_manager as fvm

        async def main(page: ft.Page):
            vibration = fvm.VibrationManager()

            async def start_alarm(e):
                await vibration.waveform(
                    pattern=[0, 500, 300],
                    amplitudes=[0, 255, 0],
                    repeat=0,
                    usage=fvm.VibrationUsage.ALARM,
                )

            async def stop_alarm(e):
                await vibration.cancel()

            page.add(
                ft.Button("Start alarm vibration", on_click=start_alarm),
                ft.Button("Stop", on_click=stop_alarm),
            )
        ```

    Note:
        The underlying plugin supports Android and iOS. On iOS, custom
        waveforms fall back to a single system vibration. On desktop and web,
        capability checks report no vibrator and operations return a
        ``VibrationResult`` with a non-success status.
    """

    async def vibrate(
        self,
        duration: ft.Duration | int = _DEFAULT_DURATION_MS,
        amplitude: int | None = None,
        usage: VibrationUsage | str = VibrationUsage.TOUCH,
    ) -> VibrationResult:
        """Trigger a single vibration.

        Args:
            duration: Length of the vibration as an ``flet.Duration`` or an
                integer number of milliseconds. Must be greater than zero.
            amplitude: Optional intensity between 1 and 255. Ignored on devices
                without amplitude control.
            usage: Semantic usage category used for system policies.

        Returns:
            The structured result from the native plugin.
        """
        args = {
            "duration": _duration_ms(duration, "duration", allow_zero=False),
            "amplitude": (
                None
                if amplitude is None
                else _amplitude(amplitude, "amplitude", allow_zero=False)
            ),
            "usage": _enum_value(usage, VibrationUsage, "usage"),
        }
        return VibrationResult.from_dict(await self._invoke("vibrate", args))

    async def haptic(
        self,
        type: HapticType | str = HapticType.MEDIUM,
    ) -> VibrationResult:
        """Trigger a short haptic feedback tick.

        Args:
            type: The haptic style to play.

        Returns:
            The structured result from the native plugin.
        """
        args = {"type": _enum_value(type, HapticType, "type")}
        return VibrationResult.from_dict(await self._invoke("haptic", args))

    async def notification(
        self,
        type: NotificationType | str = NotificationType.SUCCESS,
    ) -> VibrationResult:
        """Trigger a pre-configured notification vibration pattern.

        Args:
            type: The notification pattern to play (success, warning, or error).

        Returns:
            The structured result from the native plugin.
        """
        args = {"type": _enum_value(type, NotificationType, "type")}
        return VibrationResult.from_dict(await self._invoke("notification", args))

    async def waveform(
        self,
        pattern: Sequence[ft.Duration | int],
        amplitudes: Sequence[int] | None = None,
        repeat: int = -1,
        usage: VibrationUsage | str = VibrationUsage.TOUCH,
    ) -> VibrationResult:
        """Trigger a custom vibration waveform.

        Pattern entries alternate between pause and vibration durations,
        starting with a pause (for example ``[0, 500, 300]`` waits 0 ms, vibrates
        500 ms, then pauses 300 ms).

        Args:
            pattern: Non-empty sequence of durations as ``flet.Duration`` objects
                or integer milliseconds. Values must be non-negative.
            amplitudes: Optional sequence with one amplitude (0-255) per pattern
                entry. Its length must match ``pattern``.
            repeat: Index in ``pattern`` to loop from, or ``-1`` to play once.
                Use ``0`` (or another pattern index) for a repeating alarm.
            usage: Semantic usage category used for system policies. Use
                ``VibrationUsage.ALARM`` for alarm/timer vibration.

        Returns:
            The structured result from the native plugin.
        """
        if isinstance(pattern, (str, bytes)) or not isinstance(pattern, Sequence):
            raise TypeError("pattern must be a sequence of durations")
        pattern_ms = [
            _duration_ms(entry, f"pattern[{index}]", allow_zero=True)
            for index, entry in enumerate(pattern)
        ]
        if not pattern_ms:
            raise ValueError("pattern must not be empty")

        amplitude_list: list[int] | None = None
        if amplitudes is not None:
            if isinstance(amplitudes, (str, bytes)) or not isinstance(
                amplitudes, Sequence
            ):
                raise TypeError("amplitudes must be a sequence of integers")
            amplitude_list = [
                _amplitude(entry, f"amplitudes[{index}]", allow_zero=True)
                for index, entry in enumerate(amplitudes)
            ]
            if len(amplitude_list) != len(pattern_ms):
                raise ValueError(
                    "amplitudes length "
                    f"({len(amplitude_list)}) must match pattern length "
                    f"({len(pattern_ms)})"
                )

        if isinstance(repeat, bool) or not isinstance(repeat, int):
            raise TypeError(f"repeat must be an int, got {type(repeat).__name__}")
        if repeat < -1 or repeat >= len(pattern_ms):
            raise ValueError(
                f"repeat must be -1 or an index into pattern "
                f"(0..{len(pattern_ms) - 1}), got {repeat}"
            )

        args = {
            "pattern": pattern_ms,
            "amplitudes": amplitude_list,
            "repeat": repeat,
            "usage": _enum_value(usage, VibrationUsage, "usage"),
        }
        return VibrationResult.from_dict(await self._invoke("waveform", args))

    async def cancel(self) -> VibrationResult:
        """Cancel any active or repeating vibration."""
        return VibrationResult.from_dict(await self._invoke("cancel"))

    async def is_supported(self) -> bool:
        """Return whether vibration is supported on the current platform."""
        return bool(await self._invoke_method("is_supported", {}))

    async def has_vibrator(self) -> bool:
        """Return whether the device has a physical vibrator motor."""
        return bool(await self._invoke_method("has_vibrator", {}))

    async def has_amplitude_control(self) -> bool:
        """Return whether the device supports variable vibration amplitude."""
        return bool(await self._invoke_method("has_amplitude_control", {}))

    async def capabilities(self) -> VibrationCapabilities:
        """Query the device's vibration capabilities."""
        return VibrationCapabilities.from_dict(await self._invoke("capabilities"))

    async def _invoke(
        self,
        method_name: str,
        arguments: Mapping[str, Any] | None = None,
    ) -> Mapping[str, Any]:
        payload = await self._invoke_method(method_name, dict(arguments or {}))
        return payload if isinstance(payload, Mapping) else {}
