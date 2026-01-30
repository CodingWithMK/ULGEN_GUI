"""Vehicle page for v2 UI."""

from __future__ import annotations

from typing import Optional, Dict


from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QFrame,
    QScrollArea,
    QSizePolicy,
    QListWidget,
    QListWidgetItem,
    QProgressBar,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont

from ulgen.core.theme import ThemeManager, ColorScheme
from ulgen.utils.platform import PlatformDetector
from ulgen.models.telemetry import TelemetryService, TelemetryData
from ulgen.ui.components.cards import ResponsiveCard, create_card_with_theme
from ulgen.ui.widgets.video_feed import VideoFeedWidget


class VehiclePage(QWidget):
    """Vehicle overview page with video, telemetry, and diagnostics."""

    def __init__(
        self,
        theme_manager: ThemeManager,
        platform_detector: PlatformDetector,
        telemetry_service: Optional[TelemetryService] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.platform_detector = platform_detector
        self.telemetry_service = telemetry_service

        self._setup_ui()

        if self.theme_manager:
            self.theme_manager.theme_changed.connect(self._on_theme_changed)
        if self.telemetry_service:
            self.telemetry_service.data_updated.connect(self._update_telemetry)

    def _setup_ui(self) -> None:
        colors = self.theme_manager.get_current_colors()
        self.setStyleSheet(f"background-color: {colors.bg_color};")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(20)

        content_layout.addLayout(self._create_topbar())
        content_layout.addLayout(self._create_hardware_navbar())
        content_layout.addLayout(self._create_main_grid())

        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)

    def _create_topbar(self) -> QHBoxLayout:
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()

        platform_info = self.platform_detector.get_platform_info()

        bar = QHBoxLayout()
        bar.setContentsMargins(0, 0, 0, 8)

        title = QLabel("VEHICLE OVERVIEW")
        title.setFont(QFont(font_family, 22, QFont.Bold))
        title.setStyleSheet(f"color: {colors.primary_color}; border: none;")

        subtitle = QLabel("Real-time vehicle status and diagnostics")
        subtitle.setFont(QFont(font_family, 12))
        subtitle.setStyleSheet(f"color: {colors.text_secondary}; border: none;")

        system_label = QLabel(f"Raspberry Pi 5 • {platform_info[0]}")
        system_label.setFont(QFont(font_family, 11))
        system_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")

        left = QVBoxLayout()
        left.setSpacing(2)
        left.addWidget(title)
        left.addWidget(subtitle)
        left.addWidget(system_label)

        bar.addLayout(left)
        bar.addStretch()

        right = QVBoxLayout()
        right.setSpacing(6)

        status = QLabel("🟢 Online")
        status.setFont(QFont(font_family, 12))
        status.setStyleSheet(f"color: {colors.success_color}; border: none;")

        self.ai_chip = QLabel("AI LINK • STABLE")
        self.ai_chip.setFont(QFont(font_family, 10, QFont.Bold))
        self.ai_chip.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                background: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: 10px;
                padding: 4px 10px;
            }}
        """)

        right.addWidget(status, 0, Qt.AlignRight)
        right.addWidget(self.ai_chip, 0, Qt.AlignRight)

        bar.addLayout(right)

        return bar

    def _create_hardware_navbar(self) -> QHBoxLayout:
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()

        self.hardware_bar = QFrame()
        self.hardware_bar.setStyleSheet(f"""
            QFrame {{
                background: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: {border_radius};
            }}
        """)

        layout = QHBoxLayout(self.hardware_bar)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(16)

        self.hardware_title = QLabel("Raspberry Pi 5 • Hardware")
        self.hardware_title.setFont(QFont(font_family, 12, QFont.Bold))
        self.hardware_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        layout.addWidget(self.hardware_title)

        layout.addStretch()

        self.hw_metric_values: Dict[str, QLabel] = {}
        self.hw_metric_chips: Dict[str, QFrame] = {}
        metrics = [
            ("battery", "Battery", "--%"),
            ("cpu_temp", "CPU Temp", "--°C"),
            ("cpu_load", "CPU Load", "--%"),
            ("memory", "Memory", "--%"),
            ("disk", "Disk", "--%"),
        ]
        for key, label_text, value_text in metrics:
            chip, value_label = self._create_metric_chip(label_text, value_text, colors)
            self.hw_metric_values[key] = value_label
            self.hw_metric_chips[key] = chip
            layout.addWidget(chip)

        self._start_hardware_timer()

        container = QHBoxLayout()
        container.addWidget(self.hardware_bar)
        return container

    def _create_metric_chip(
        self, label_text: str, value_text: str, colors: ColorScheme
    ) -> tuple[QFrame, QLabel]:
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()

        chip = QFrame()
        chip.setStyleSheet(f"""
            QFrame {{
                background: {colors.bg_color};
                border: 1px solid {colors.card_border};
                border-radius: {border_radius};
            }}
        """)
        chip_layout = QVBoxLayout(chip)
        chip_layout.setContentsMargins(10, 6, 10, 6)
        chip_layout.setSpacing(2)

        label = QLabel(label_text.upper())
        label.setFont(QFont(font_family, 9, QFont.Bold))
        label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")

        value = QLabel(value_text)
        value.setFont(QFont(font_family, 12, QFont.Bold))
        value.setStyleSheet(f"color: {colors.primary_color}; border: none;")

        chip_layout.addWidget(label)
        chip_layout.addWidget(value)

        return chip, value

    def _start_hardware_timer(self) -> None:
        if hasattr(self, "hardware_timer"):
            return

        self.hardware_timer = QTimer(self)
        self.hardware_timer.timeout.connect(self._refresh_hardware_metrics)
        self.hardware_timer.start(2000)
        self._refresh_hardware_metrics()

    def _refresh_hardware_metrics(self) -> None:
        snapshot = self.platform_detector.get_hardware_snapshot()
        self._update_metric_value("battery", snapshot.battery_percent, "{value}%")
        self._update_metric_value("cpu_temp", snapshot.cpu_temp_c, "{value:.1f}°C")
        self._update_metric_value("cpu_load", snapshot.cpu_load_percent, "{value:.0f}%")
        self._update_metric_value(
            "memory", snapshot.memory_used_percent, "{value:.0f}%"
        )
        self._update_metric_value("disk", snapshot.disk_used_percent, "{value:.0f}%")
        if hasattr(self, "hardware_title"):
            device = self.platform_detector.get_device_model()
            self.hardware_title.setText(f"{device} • Hardware")

    def _update_metric_value(self, key: str, value: Optional[float], fmt: str) -> None:
        if not hasattr(self, "hw_metric_values"):
            return
        label = self.hw_metric_values.get(key)
        if label is None:
            return
        if value is None:
            label.setText("--")
        else:
            label.setText(fmt.format(value=value))

    def _create_main_grid(self) -> QGridLayout:
        colors = self.theme_manager.get_current_colors()
        border_radius = self.platform_detector.get_border_radius()
        font_family = self.platform_detector.get_font_family()

        grid = QGridLayout()
        grid.setSpacing(20)

        # Video card
        self.video_card = create_card_with_theme(ResponsiveCard, colors, border_radius)
        video_layout = QVBoxLayout()
        video_title = QLabel("Live Vehicle Feed")
        video_title.setFont(QFont(font_family, 14, QFont.Bold))
        video_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        self.vehicle_video = VideoFeedWidget(bg_color=colors.card_color)
        video_layout.addWidget(video_title)
        video_layout.addWidget(self.vehicle_video)
        self.video_card.add_layout(video_layout)

        # Telemetry summary card (larger, widget-based)
        self.telemetry_card = create_card_with_theme(
            ResponsiveCard, colors, border_radius
        )
        telem_layout = QVBoxLayout()
        telem_title = QLabel("Vehicle Status")
        telem_title.setFont(QFont(font_family, 15, QFont.Bold))
        telem_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        telem_layout.addWidget(telem_title)

        stats_grid = QGridLayout()
        stats_grid.setSpacing(12)

        self.altitude_label = QLabel("ALTITUDE")
        self.altitude_label.setFont(QFont(font_family, 10, QFont.Bold))
        self.altitude_label.setStyleSheet(
            f"color: {colors.text_secondary}; border: none;"
        )
        self.altitude_value = QLabel("-- m")
        self.altitude_value.setFont(QFont(font_family, 20, QFont.Bold))
        self.altitude_value.setStyleSheet(
            f"color: {colors.primary_color}; border: none;"
        )

        self.speed_label = QLabel("SPEED")
        self.speed_label.setFont(QFont(font_family, 10, QFont.Bold))
        self.speed_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
        self.speed_value = QLabel("-- km/s")
        self.speed_value.setFont(QFont(font_family, 20, QFont.Bold))
        self.speed_value.setStyleSheet(f"color: {colors.info_color}; border: none;")

        stats_grid.addWidget(self.altitude_label, 0, 0)
        stats_grid.addWidget(self.altitude_value, 1, 0)
        stats_grid.addWidget(self.speed_label, 0, 1)
        stats_grid.addWidget(self.speed_value, 1, 1)

        self.battery_label = QLabel("BATTERY")
        self.battery_label.setFont(QFont(font_family, 10, QFont.Bold))
        self.battery_label.setStyleSheet(
            f"color: {colors.text_secondary}; border: none;"
        )
        self.battery_progress = QProgressBar()
        self.battery_progress.setRange(0, 100)
        self.battery_progress.setValue(0)
        self.battery_progress.setFormat("%p%")
        self.battery_progress.setStyleSheet(f"""
            QProgressBar {{
                background: {colors.bg_color};
                border: none;
                border-radius: 6px;
                text-align: center;
                height: 22px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #43a047, stop:1 #66bb6a);
                border-radius: 6px;
            }}
        """)

        self.signal_label = QLabel("SIGNAL")
        self.signal_label.setFont(QFont(font_family, 10, QFont.Bold))
        self.signal_label.setStyleSheet(
            f"color: {colors.text_secondary}; border: none;"
        )
        self.signal_progress = QProgressBar()
        self.signal_progress.setRange(0, 100)
        self.signal_progress.setValue(0)
        self.signal_progress.setFormat("%p%")
        self.signal_progress.setStyleSheet(f"""
            QProgressBar {{
                background: {colors.bg_color};
                border: none;
                border-radius: 6px;
                text-align: center;
                height: 22px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1976d2, stop:1 #42a5f5);
                border-radius: 6px;
            }}
        """)

        if hasattr(self, "ai_chip"):
            self.ai_chip.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_color};
                    background: {colors.card_color};
                    border: 1px solid {colors.card_border};
                    border-radius: 10px;
                    padding: 4px 10px;
                }}
            """)

        stats_grid.addWidget(self.battery_label, 2, 0)
        stats_grid.addWidget(self.battery_progress, 3, 0)
        stats_grid.addWidget(self.signal_label, 2, 1)
        stats_grid.addWidget(self.signal_progress, 3, 1)

        telem_layout.addLayout(stats_grid)
        telem_layout.addStretch()
        self.telemetry_card.add_layout(telem_layout)

        # Diagnostics card
        self.diagnostics_card = create_card_with_theme(
            ResponsiveCard, colors, border_radius
        )
        diag_layout = QVBoxLayout()
        diag_title = QLabel("Diagnostics")
        diag_title.setFont(QFont(font_family, 14, QFont.Bold))
        diag_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        diag_layout.addWidget(diag_title)

        self.diag_list = QListWidget()
        self.diag_list.setStyleSheet(f"""
            QListWidget {{
                background: {colors.card_color};
                color: {colors.text_secondary};
                border: none;
            }}
        """)
        for item in [
            "Motor temp normal",
            "Battery health OK",
            "GPS lock stable",
            "No active faults",
        ]:
            QListWidgetItem(item, self.diag_list)
        diag_layout.addWidget(self.diag_list)
        self.diagnostics_card.add_layout(diag_layout)

        # Mission card
        self.mission_card = create_card_with_theme(
            ResponsiveCard, colors, border_radius
        )
        mission_layout = QVBoxLayout()
        mission_title = QLabel("Mission Queue")
        mission_title.setFont(QFont(font_family, 14, QFont.Bold))
        mission_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        mission_layout.addWidget(mission_title)

        self.mission_list = QListWidget()
        self.mission_list.setStyleSheet(f"""
            QListWidget {{
                background: {colors.card_color};
                color: {colors.text_secondary};
                border: none;
            }}
        """)
        for item in [
            "Route A - Pending",
            "Survey B - Ready",
            "Return to Base - Scheduled",
        ]:
            QListWidgetItem(item, self.mission_list)
        mission_layout.addWidget(self.mission_list)
        self.mission_card.add_layout(mission_layout)

        # Place in grid
        grid.addWidget(self.video_card, 0, 0, 2, 6)
        grid.addWidget(self.telemetry_card, 0, 6, 1, 3)
        grid.addWidget(self.diagnostics_card, 1, 6, 1, 3)
        grid.addWidget(self.mission_card, 0, 9, 2, 3)

        for col in range(12):
            grid.setColumnStretch(col, 1)

        return grid

    def _update_telemetry(self, data: TelemetryData) -> None:
        self.altitude_value.setText(f"{data.altitude:.1f} m")
        self.speed_value.setText(f"{data.speed:.1f} km/s")
        self.battery_progress.setValue(data.battery_level)
        self.signal_progress.setValue(data.signal_strength)

    def _on_theme_changed(self, colors: ColorScheme) -> None:
        self.setStyleSheet(f"background-color: {colors.bg_color};")
        if hasattr(self, "vehicle_video"):
            self.vehicle_video.apply_theme(colors)

        border_radius = self.platform_detector.get_border_radius()
        for card in (
            self.video_card,
            self.telemetry_card,
            self.diagnostics_card,
            self.mission_card,
        ):
            card.apply_theme(colors, border_radius)

        for lbl in (
            self.altitude_label,
            self.speed_label,
            self.battery_label,
            self.signal_label,
        ):
            lbl.setStyleSheet(f"color: {colors.text_secondary}; border: none;")

        self.altitude_value.setStyleSheet(
            f"color: {colors.primary_color}; border: none;"
        )
        self.speed_value.setStyleSheet(f"color: {colors.info_color}; border: none;")

        self.battery_progress.setStyleSheet(f"""
            QProgressBar {{
                background: {colors.bg_color};
                border: none;
                border-radius: 6px;
                text-align: center;
                height: 22px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #43a047, stop:1 #66bb6a);
                border-radius: 6px;
            }}
        """)
        self.signal_progress.setStyleSheet(f"""
            QProgressBar {{
                background: {colors.bg_color};
                border: none;
                border-radius: 6px;
                text-align: center;
                height: 22px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1976d2, stop:1 #42a5f5);
                border-radius: 6px;
            }}
        """)

        self.diag_list.setStyleSheet(f"""
            QListWidget {{
                background: {colors.card_color};
                color: {colors.text_secondary};
                border: none;
            }}
        """)
        self.mission_list.setStyleSheet(f"""
            QListWidget {{
                background: {colors.card_color};
                color: {colors.text_secondary};
                border: none;
            }}
        """)

        if hasattr(self, "hardware_bar"):
            self.hardware_bar.setStyleSheet(f"""
                QFrame {{
                    background: {colors.card_color};
                    border: 1px solid {colors.card_border};
                    border-radius: {border_radius};
                }}
            """)

        if hasattr(self, "hardware_title"):
            self.hardware_title.setStyleSheet(
                f"color: {colors.text_color}; border: none;"
            )

        if hasattr(self, "hw_metric_chips"):
            for key, chip in self.hw_metric_chips.items():
                chip.setStyleSheet(f"""
                    QFrame {{
                        background: {colors.bg_color};
                        border: 1px solid {colors.card_border};
                        border-radius: {border_radius};
                    }}
                """)
            for key, value_label in self.hw_metric_values.items():
                value_label.setStyleSheet(
                    f"color: {colors.primary_color}; border: none;"
                )
            for chip in self.hw_metric_chips.values():
                labels = chip.findChildren(QLabel)
                if labels:
                    labels[0].setStyleSheet(
                        f"color: {colors.text_secondary}; border: none;"
                    )
