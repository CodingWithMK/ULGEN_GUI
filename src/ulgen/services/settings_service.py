"""Settings persistence service for the new UI (v2).

Uses Qt QSettings for cross-platform storage while keeping the old UI untouched.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from PySide6.QtCore import QObject, Signal, QSettings


@dataclass(frozen=True)
class SettingsDefaults:
    """Default settings values for the v2 UI."""

    theme: str = "system"
    telemetry_interval_ms: int = 500
    video_device: int = 0
    show_debug: bool = False


class SettingsService(QObject):
    """Thin wrapper around QSettings with change signals."""

    settings_changed = Signal(str, object)  # key, value

    def __init__(self, org: str = "ULGEN", app: str = "ULGEN_GUI_V2") -> None:
        super().__init__()
        self._settings = QSettings(org, app)
        self._defaults = SettingsDefaults()

    def get(self, key: str, default: Any | None = None) -> Any:
        if default is None:
            default = self._default_for(key)
        return self._settings.value(key, default)

    def set(self, key: str, value: Any) -> None:
        self._settings.setValue(key, value)
        self._settings.sync()
        self.settings_changed.emit(key, value)

    def all(self) -> Dict[str, Any]:
        return {
            "theme": self.get("theme"),
            "telemetry_interval_ms": int(self.get("telemetry_interval_ms")),
            "video_device": int(self.get("video_device")),
            "show_debug": bool(self.get("show_debug")),
        }

    def reset_to_defaults(self) -> None:
        defaults = self._defaults
        self.set("theme", defaults.theme)
        self.set("telemetry_interval_ms", defaults.telemetry_interval_ms)
        self.set("video_device", defaults.video_device)
        self.set("show_debug", defaults.show_debug)

    def _default_for(self, key: str) -> Any:
        defaults = self._defaults
        if key == "theme":
            return defaults.theme
        if key == "telemetry_interval_ms":
            return defaults.telemetry_interval_ms
        if key == "video_device":
            return defaults.video_device
        if key == "show_debug":
            return defaults.show_debug
        return None
