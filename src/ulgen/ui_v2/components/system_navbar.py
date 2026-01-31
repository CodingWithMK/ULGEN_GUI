"""System info navbar component for UI v2.1.

Displays real-time system metrics in a horizontal bar.
"""

from __future__ import annotations

from typing import Optional

from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLabel,
    QFrame,
    QSizePolicy,
)
from PySide6.QtCore import Qt

from ulgen.core.theme import ThemeManager, ColorScheme
from ulgen.utils.platform import PlatformDetector
from ulgen.services.system_monitor import SystemMonitorService, SystemMetrics


class SystemMetricChip(QFrame):
    """Small chip displaying a single system metric."""

    def __init__(
        self,
        icon: str,
        label: str,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("metric_chip")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(8)

        self._icon = QLabel(icon)
        self._icon.setObjectName("chip_icon")

        self._value = QLabel("--")
        self._value.setObjectName("chip_value")

        self._label = QLabel(label)
        self._label.setObjectName("chip_label")

        layout.addWidget(self._icon)
        layout.addWidget(self._value)
        layout.addWidget(self._label)

    def set_value(self, value: str) -> None:
        """Update displayed value."""
        self._value.setText(value)

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to chip."""
        self.setStyleSheet(f"""
            QFrame#metric_chip {{
                background-color: {colors.bg_color};
                border: 1px solid {colors.card_border};
                border-radius: 6px;
                min-height: 36px;
            }}
        """)

        self._icon.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_secondary};
                font-size: 14px;
                border: none;
                background: transparent;
            }}
        """)

        self._value.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 13px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        self._label.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_secondary};
                font-family: {font_family};
                font-size: 11px;
                border: none;
                background: transparent;
            }}
        """)


class SystemInfoNavbar(QWidget):
    """Horizontal navbar showing system metrics.

    Displays: Battery, CPU, Memory, Disk, Network Up/Down
    """

    def __init__(
        self,
        theme_manager: ThemeManager,
        platform_detector: PlatformDetector,
        system_monitor: SystemMonitorService,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.theme_manager = theme_manager
        self.platform_detector = platform_detector
        self.system_monitor = system_monitor

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(48)

        self._setup_ui()
        self._connect_signals()
        self._apply_theme()

    def _setup_ui(self) -> None:
        """Setup navbar UI."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 4, 16, 4)
        layout.setSpacing(12)

        # Device label
        self._device_label = QLabel("")
        self._device_label.setObjectName("device_label")
        layout.addWidget(self._device_label)

        layout.addStretch()

        # Metric chips
        self._battery_chip = SystemMetricChip("", "BAT", self)
        self._cpu_chip = SystemMetricChip("", "CPU", self)
        self._memory_chip = SystemMetricChip("", "MEM", self)
        self._disk_chip = SystemMetricChip("", "DISK", self)
        self._download_chip = SystemMetricChip("", "DOWN", self)
        self._upload_chip = SystemMetricChip("", "UP", self)

        layout.addWidget(self._battery_chip)
        layout.addWidget(self._cpu_chip)
        layout.addWidget(self._memory_chip)
        layout.addWidget(self._disk_chip)
        layout.addWidget(self._download_chip)
        layout.addWidget(self._upload_chip)

    def _connect_signals(self) -> None:
        """Connect signals."""
        self.theme_manager.theme_changed.connect(self._apply_theme)
        self.system_monitor.metrics_updated.connect(self._update_metrics)

    def _update_metrics(self, metrics: SystemMetrics) -> None:
        """Update all metric displays."""
        # Battery
        if metrics.battery_percent is not None:
            bat_text = f"{metrics.battery_percent}%"
            if metrics.battery_charging:
                bat_text += ""
            self._battery_chip.set_value(bat_text)
        else:
            self._battery_chip.set_value("N/A")

        # CPU
        self._cpu_chip.set_value(f"{metrics.cpu_percent:.0f}%")

        # Memory
        self._memory_chip.set_value(f"{metrics.memory_percent:.0f}%")

        # Disk
        self._disk_chip.set_value(f"{metrics.disk_percent:.0f}%")

        # Network
        self._download_chip.set_value(f"{metrics.network_download_speed:.1f} MB/s")
        self._upload_chip.set_value(f"{metrics.network_upload_speed:.1f} MB/s")

        # Update device label
        self._device_label.setText(f" {metrics.device_model}")

    def _apply_theme(self, colors: Optional[ColorScheme] = None) -> None:
        """Apply theme to navbar."""
        if colors is None:
            colors = self.theme_manager.get_current_colors()

        font_family = self.platform_detector.get_font_family()

        self.setStyleSheet(f"""
            SystemInfoNavbar {{
                background-color: {colors.card_color};
                border-bottom: 1px solid {colors.card_border};
            }}
        """)

        self._device_label.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 14px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        # Apply to all chips
        for chip in [
            self._battery_chip,
            self._cpu_chip,
            self._memory_chip,
            self._disk_chip,
            self._download_chip,
            self._upload_chip,
        ]:
            chip.apply_theme(colors, font_family)
