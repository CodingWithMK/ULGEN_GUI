"""Drone page for v2 UI."""

from __future__ import annotations

from typing import Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QLCDNumber, QProgressBar
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from ulgen.core.theme import ThemeManager, ColorScheme
from ulgen.utils.platform import PlatformDetector
from ulgen.models.telemetry import TelemetryService, TelemetryData
from ulgen.ui.components.cards import ResponsiveCard, create_card_with_theme
from ulgen.ui.widgets.video_feed import VideoFeedWidget
from ulgen.ui.widgets.instruments import ArtificialHorizon, ClimbIndicator


class DronePageV2(QWidget):
    """Drone telemetry and control page for v2 UI."""

    back_to_vehicle_requested = Signal()
    takeoff_requested = Signal()
    landing_requested = Signal()

    def __init__(self, theme_manager: ThemeManager, platform_detector: PlatformDetector,
                 telemetry_service: TelemetryService, parent: Optional[QWidget] = None) -> None:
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

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        layout.addLayout(self._create_header())
        layout.addLayout(self._create_main_grid(), 1)
        layout.addLayout(self._create_controls())

    def _create_header(self) -> QHBoxLayout:
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()

        platform_info = self.platform_detector.get_platform_info()

        header = QHBoxLayout()
        left = QVBoxLayout()
        left.setSpacing(2)

        title = QLabel("DRONE CONTROL & TELEMETRY")
        title.setFont(QFont(font_family, 22, QFont.Bold))
        title.setStyleSheet(f"color: {colors.primary_color}; border: none;")

        subtitle = QLabel("Flight instrumentation and live feed")
        subtitle.setFont(QFont(font_family, 12))
        subtitle.setStyleSheet(f"color: {colors.text_secondary}; border: none;")

        system_label = QLabel(f"Raspberry Pi 5 • {platform_info[0]}")
        system_label.setFont(QFont(font_family, 11))
        system_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")

        left.addWidget(title)
        left.addWidget(subtitle)
        left.addWidget(system_label)

        header.addLayout(left)
        header.addStretch()

        status = QLabel("🟢 Active Flight")
        status.setFont(QFont(font_family, 12))
        status.setStyleSheet(f"color: {colors.success_color}; border: none;")
        header.addWidget(status)

        return header

    def _create_main_grid(self) -> QGridLayout:
        colors = self.theme_manager.get_current_colors()
        border_radius = self.platform_detector.get_border_radius()
        font_family = self.platform_detector.get_font_family()

        grid = QGridLayout()
        grid.setSpacing(20)

        # Flight data card
        self.flight_card = create_card_with_theme(ResponsiveCard, colors, border_radius)
        flight_layout = QVBoxLayout()
        flight_title = QLabel("Flight Data")
        flight_title.setFont(QFont(font_family, 15, QFont.Bold))
        flight_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        flight_layout.addWidget(flight_title)

        lcd_grid = QGridLayout()
        lcd_grid.setSpacing(12)

        altitude_label = QLabel("Altitude (m)")
        altitude_label.setFont(QFont(font_family, 12, QFont.Bold))
        altitude_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
        self.altitude_lcd = QLCDNumber()
        self.altitude_lcd.setDigitCount(5)
        self.altitude_lcd.setSegmentStyle(QLCDNumber.Flat)
        self.altitude_lcd.setStyleSheet(f"background: {colors.bg_color}; color: {colors.primary_color};")
        self.altitude_lcd.setMinimumHeight(70)

        speed_label = QLabel("Speed (km/s)")
        speed_label.setFont(QFont(font_family, 12, QFont.Bold))
        speed_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
        self.speed_lcd = QLCDNumber()
        self.speed_lcd.setDigitCount(5)
        self.speed_lcd.setSegmentStyle(QLCDNumber.Flat)
        self.speed_lcd.setStyleSheet(f"background: {colors.bg_color}; color: {colors.info_color};")
        self.speed_lcd.setMinimumHeight(70)

        lcd_grid.addWidget(altitude_label, 0, 0)
        lcd_grid.addWidget(self.altitude_lcd, 1, 0)
        lcd_grid.addWidget(speed_label, 0, 1)
        lcd_grid.addWidget(self.speed_lcd, 1, 1)

        status_grid = QGridLayout()
        status_grid.setSpacing(12)

        battery_label = QLabel("Battery")
        battery_label.setFont(QFont(font_family, 12, QFont.Bold))
        battery_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
        self.battery_progress = QProgressBar()
        self.battery_progress.setRange(0, 100)
        self.battery_progress.setValue(80)
        self.battery_progress.setFormat("%p%")
        self.battery_progress.setStyleSheet(f"""
            QProgressBar {{
                background: {colors.bg_color};
                border: none;
                border-radius: 5px;
                text-align: center;
                height: 22px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #43a047, stop:1 #66bb6a);
                border-radius: 5px;
            }}
        """)

        signal_label = QLabel("Signal")
        signal_label.setFont(QFont(font_family, 12, QFont.Bold))
        signal_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
        self.signal_progress = QProgressBar()
        self.signal_progress.setRange(0, 100)
        self.signal_progress.setValue(90)
        self.signal_progress.setFormat("%p%")
        self.signal_progress.setStyleSheet(f"""
            QProgressBar {{
                background: {colors.bg_color};
                border: none;
                border-radius: 5px;
                text-align: center;
                height: 22px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1976d2, stop:1 #42a5f5);
                border-radius: 5px;
            }}
        """)

        status_grid.addWidget(battery_label, 0, 0)
        status_grid.addWidget(self.battery_progress, 1, 0)
        status_grid.addWidget(signal_label, 0, 1)
        status_grid.addWidget(self.signal_progress, 1, 1)

        flight_layout.addLayout(lcd_grid)
        flight_layout.addSpacing(10)
        flight_layout.addLayout(status_grid)
        flight_layout.addStretch()
        self.flight_card.add_layout(flight_layout)

        # Video card
        self.video_card = create_card_with_theme(ResponsiveCard, colors, border_radius)
        video_layout = QVBoxLayout()
        video_title = QLabel("Drone Camera")
        video_title.setFont(QFont(font_family, 14, QFont.Bold))
        video_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        self.drone_video = VideoFeedWidget(bg_color=colors.card_color)
        video_layout.addWidget(video_title)
        video_layout.addWidget(self.drone_video)
        self.video_card.add_layout(video_layout)

        # Instruments card
        self.instruments_card = create_card_with_theme(ResponsiveCard, colors, border_radius)
        instr_layout = QVBoxLayout()
        instr_title = QLabel("Flight Instruments")
        instr_title.setFont(QFont(font_family, 14, QFont.Bold))
        instr_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        instr_layout.addWidget(instr_title)

        instr_grid = QHBoxLayout()
        self.horizon = ArtificialHorizon()
        self.climb = ClimbIndicator()
        instr_grid.addWidget(self.horizon)
        instr_grid.addWidget(self.climb)

        instr_layout.addLayout(instr_grid)
        self.instruments_card.add_layout(instr_layout)

        grid.addWidget(self.flight_card, 0, 0, 1, 3)
        grid.addWidget(self.video_card, 1, 0, 1, 3)
        grid.addWidget(self.instruments_card, 0, 3, 2, 3)

        return grid

    def _create_controls(self) -> QHBoxLayout:
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()

        layout = QHBoxLayout()
        layout.setSpacing(12)

        self.back_btn = QPushButton("← Back to Vehicle")
        self.takeoff_btn = QPushButton("Takeoff")
        self.land_btn = QPushButton("Land")

        for btn in (self.back_btn, self.takeoff_btn, self.land_btn):
            btn.setFont(QFont(font_family, 12, QFont.Bold))
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {colors.card_color};
                    color: {colors.text_color};
                    border-radius: {border_radius};
                    padding: 8px 14px;
                }}
                QPushButton:hover {{
                    background: {colors.accent_color};
                    color: white;
                }}
            """)

        self.back_btn.clicked.connect(self.back_to_vehicle_requested.emit)
        self.takeoff_btn.clicked.connect(self.takeoff_requested.emit)
        self.land_btn.clicked.connect(self.landing_requested.emit)

        layout.addWidget(self.back_btn)
        layout.addStretch()
        layout.addWidget(self.takeoff_btn)
        layout.addWidget(self.land_btn)

        return layout

    def _update_telemetry(self, data: TelemetryData) -> None:
        self.altitude_lcd.display(f"{data.altitude:05.1f}")
        self.speed_lcd.display(f"{data.speed:05.1f}")
        self.battery_progress.setValue(data.battery_level)
        self.signal_progress.setValue(data.signal_strength)
        self.horizon.update_attitude(data.roll, data.pitch)
        self.climb.update_climb_rate(data.climb_rate)

    def _on_theme_changed(self, colors: ColorScheme) -> None:
        self.setStyleSheet(f"background-color: {colors.bg_color};")
        if hasattr(self, "drone_video"):
            self.drone_video.apply_theme(colors)

        border_radius = self.platform_detector.get_border_radius()
        for btn in (self.back_btn, self.takeoff_btn, self.land_btn):
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {colors.card_color};
                    color: {colors.text_color};
                    border-radius: {border_radius};
                    padding: 8px 14px;
                }}
                QPushButton:hover {{
                    background: {colors.accent_color};
                    color: white;
                }}
            """)

        border_radius = self.platform_detector.get_border_radius()
        for card in (self.flight_card, self.video_card, self.instruments_card):
            card.apply_theme(colors, border_radius)
