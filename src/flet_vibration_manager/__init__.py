"""Flet wrapper for the ``flutter_vibration_manager`` Flutter plugin.

The package ships a Python ``ft.Service`` and a bundled Flutter extension.
When installed in a Flet project, ``flet build`` discovers the extension and
adds it to the generated Flutter app automatically.
"""

from .enums import HapticType, NotificationType, VibrationStatus, VibrationUsage
from .models import VibrationCapabilities, VibrationResult
from .vibration_manager import VibrationManager

__version__ = "0.1.0"

__all__ = [
    "HapticType",
    "NotificationType",
    "VibrationCapabilities",
    "VibrationManager",
    "VibrationResult",
    "VibrationStatus",
    "VibrationUsage",
    "__version__",
]
