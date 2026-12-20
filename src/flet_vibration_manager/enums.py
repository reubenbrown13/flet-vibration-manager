"""Enums mirroring the values in ``flutter_vibration_manager``."""

from enum import Enum

__all__ = [
    "HapticType",
    "NotificationType",
    "VibrationStatus",
    "VibrationUsage",
]


class HapticType(Enum):
    """Style of haptic feedback produced by :meth:`VibrationManager.haptic`."""

    LIGHT = "light"
    """A light impact feedback."""

    MEDIUM = "medium"
    """A medium impact feedback."""

    HEAVY = "heavy"
    """A heavy impact feedback."""

    RIGID = "rigid"
    """A rigid impact feedback (iOS 13+)."""

    SOFT = "soft"
    """A soft impact feedback (iOS 13+)."""

    SELECTION = "selection"
    """Feedback for selection changes."""


class NotificationType(Enum):
    """Pre-configured notification patterns for :meth:`VibrationManager.notification`."""

    SUCCESS = "success"
    """Indicates a successful operation."""

    WARNING = "warning"
    """Indicates a warning event."""

    ERROR = "error"
    """Indicates an error or failure event."""


class VibrationUsage(Enum):
    """Semantic category for a vibration request.

    On Android this maps to ``VibrationAttributes`` / ``AudioAttributes`` so
    system policies (for example Do Not Disturb and alarm volume handling) can
    treat the request appropriately.
    """

    TOUCH = "touch"
    """Touch feedback, e.g. key presses and button taps."""

    NOTIFICATION = "notification"
    """Notification feedback, e.g. incoming messages."""

    RINGTONE = "ringtone"
    """Ringtone vibration for incoming phone calls."""

    ALARM = "alarm"
    """Alarm vibration, using alarm-level system policies."""

    MEDIA = "media"
    """Vibration associated with media playback."""

    HARDWARE_FEEDBACK = "hardwareFeedback"
    """Hardware button or accessory feedback."""

    COMMUNICATION_REQUEST = "communicationRequest"
    """Communication requests such as video call invitations."""

    PHYSICAL_EMULATION = "physicalEmulation"
    """Physical emulation, e.g. game controller vibrations."""

    UNKNOWN = "unknown"
    """Unknown or default usage."""


class VibrationStatus(Enum):
    """Result status of a vibration or haptic operation."""

    SUCCESS = "success"
    """The operation succeeded."""

    UNSUPPORTED = "unsupported"
    """The device or platform does not support the requested feature."""

    UNAVAILABLE = "unavailable"
    """The vibrator is currently unavailable."""

    INVALID_ARGUMENTS = "invalidArguments"
    """Invalid arguments were passed to the native operation."""

    PERMISSION_DENIED = "permissionDenied"
    """Permission for vibration was denied."""

    PLATFORM_ERROR = "platformError"
    """An unhandled or unknown platform error occurred."""
