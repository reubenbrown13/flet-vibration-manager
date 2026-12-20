"""Result and capability models returned by :class:`VibrationManager`."""

from dataclasses import dataclass
from typing import Any, Mapping

from .enums import VibrationStatus

__all__ = ["VibrationCapabilities", "VibrationResult"]


def _mapping_value(data: Mapping[str, Any], camel_key: str, snake_key: str, default: Any) -> Any:
    if camel_key in data:
        return data[camel_key]
    return data.get(snake_key, default)


@dataclass(frozen=True)
class VibrationResult:
    """Outcome of a vibration, haptic, notification, or waveform operation."""

    status: VibrationStatus
    """Structured status reported by the native plugin."""

    message: str | None = None
    """Optional error or informational message from the platform."""

    @property
    def is_success(self) -> bool:
        """Whether the operation succeeded."""
        return self.status is VibrationStatus.SUCCESS

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> "VibrationResult":
        """Build a result from the dictionary returned by the Dart service."""
        data = data or {}
        raw_status = data.get("status")
        if isinstance(raw_status, VibrationStatus):
            status = raw_status
        else:
            try:
                status = VibrationStatus(raw_status)
            except (TypeError, ValueError):
                status = VibrationStatus.PLATFORM_ERROR
        message = data.get("message")
        if message is not None and not isinstance(message, str):
            message = str(message)
        if status is VibrationStatus.PLATFORM_ERROR and not message and raw_status is None:
            message = "Empty or malformed response from the native plugin"
        return cls(status=status, message=message)


@dataclass(frozen=True)
class VibrationCapabilities:
    """Capabilities of the vibrator hardware on the current device."""

    has_vibrator: bool = False
    """Whether the device has a physical vibrator motor."""

    supports_amplitude: bool = False
    """Whether the device supports variable amplitude control."""

    supports_haptics: bool = False
    """Whether the device supports tactile haptic feedback."""

    supports_waveform: bool = False
    """Whether the device supports custom vibration pattern waveforms."""

    @classmethod
    def from_dict(cls, data: Mapping[str, Any] | None) -> "VibrationCapabilities":
        """Build capabilities from the dictionary returned by the Dart service."""
        data = data or {}
        return cls(
            has_vibrator=bool(
                _mapping_value(data, "hasVibrator", "has_vibrator", False)
            ),
            supports_amplitude=bool(
                _mapping_value(data, "supportsAmplitude", "supports_amplitude", False)
            ),
            supports_haptics=bool(
                _mapping_value(data, "supportsHaptics", "supports_haptics", False)
            ),
            supports_waveform=bool(
                _mapping_value(data, "supportsWaveform", "supports_waveform", False)
            ),
        )
