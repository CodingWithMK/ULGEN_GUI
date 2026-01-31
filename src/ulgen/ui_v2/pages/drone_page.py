"""Drone page for UI v2.1.

Drone monitoring page with camera, battery, speed, altitude, telemetry, and flight instruments.
"""

from __future__ import annotations

from typing import Optional

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QFrame,
    QScrollArea,
    QSizePolicy,
    QProgressBar,
)
from PySide6.QtCore import Qt

from ulgen.core.theme import ThemeManager, ColorScheme
from ulgen.utils.platform import PlatformDetector
from ulgen.services.system_monitor import SystemMonitorService, SystemMetrics
from ulgen.models.telemetry import TelemetryService, TelemetryData
from ulgen.ui_v2.components.cards import Card, TitledCard, MetricCard, StatusCard
from ulgen.ui.widgets.instruments import ArtificialHorizon, ClimbIndicator


class DroneCameraWidget(QFrame):
    """Drone camera feed display widget."""

    def __init__(
        self,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("drone_camera")
        self.setMinimumSize(400, 280)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QHBoxLayout()
        header.setContentsMargins(12, 8, 12, 8)

        self._title = QLabel("Drone Camera")
        self._title.setObjectName("camera_title")
        header.addWidget(self._title)

        header.addStretch()

        # Recording indicator
        self._recording = QLabel("REC")
        self._recording.setObjectName("recording_indicator")
        header.addWidget(self._recording)

        # Live indicator
        self._status = QLabel("LIVE")
        self._status.setObjectName("live_status")
        header.addWidget(self._status)

        layout.addLayout(header)

        # Video display area
        self._video_frame = QFrame()
        self._video_frame.setObjectName("video_frame")
        self._video_frame.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        video_layout = QVBoxLayout(self._video_frame)
        video_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._placeholder = QLabel("Drone Camera Feed\n(Awaiting connection)")
        self._placeholder.setObjectName("video_placeholder")
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        video_layout.addWidget(self._placeholder)

        layout.addWidget(self._video_frame, 1)

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to camera widget."""
        self.setStyleSheet(f"""
            QFrame#drone_camera {{
                background-color: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: 8px;
            }}
        """)

        self._title.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 13px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        self._recording.setStyleSheet(f"""
            QLabel {{
                color: #ffffff;
                font-family: {font_family};
                font-size: 9px;
                font-weight: 700;
                background-color: {colors.danger_color};
                border-radius: 3px;
                padding: 2px 6px;
                margin-right: 8px;
            }}
        """)

        self._status.setStyleSheet(f"""
            QLabel {{
                color: #ffffff;
                font-family: {font_family};
                font-size: 9px;
                font-weight: 700;
                background-color: {colors.success_color};
                border-radius: 3px;
                padding: 2px 6px;
            }}
        """)

        self._video_frame.setStyleSheet(f"""
            QFrame#video_frame {{
                background-color: #000000;
                border: none;
                border-radius: 0 0 8px 8px;
            }}
        """)

        self._placeholder.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_secondary};
                font-family: {font_family};
                font-size: 14px;
                border: none;
                background: transparent;
            }}
        """)


class FlightInstrumentsPanel(QFrame):
    """Panel containing flight instruments (Artificial Horizon + Climb Indicator)."""

    def __init__(
        self,
        telemetry_service: TelemetryService,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("instruments_panel")
        self.setMinimumSize(380, 320)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Header
        self._title = QLabel("Flight Instruments")
        self._title.setObjectName("panel_title")
        layout.addWidget(self._title)

        # Instruments row
        instruments_layout = QHBoxLayout()
        instruments_layout.setSpacing(20)

        # Artificial Horizon
        horizon_container = QVBoxLayout()
        horizon_container.setSpacing(4)

        self._artificial_horizon = ArtificialHorizon(
            parent=self, telemetry_service=telemetry_service
        )
        self._artificial_horizon.setMinimumSize(250, 250)
        horizon_container.addWidget(self._artificial_horizon)

        horizon_label = QLabel("Attitude")
        horizon_label.setObjectName("instrument_label")
        horizon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        horizon_container.addWidget(horizon_label)

        instruments_layout.addLayout(horizon_container)

        # Climb Indicator
        climb_container = QVBoxLayout()
        climb_container.setSpacing(4)

        self._climb_indicator = ClimbIndicator(
            parent=self, telemetry_service=telemetry_service
        )
        self._climb_indicator.setMinimumSize(150, 250)
        climb_container.addWidget(self._climb_indicator)

        climb_label = QLabel("Climb Rate")
        climb_label.setObjectName("instrument_label")
        climb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        climb_container.addWidget(climb_label)

        instruments_layout.addLayout(climb_container)

        layout.addLayout(instruments_layout, 1)

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to instruments panel."""
        self.setStyleSheet(f"""
            QFrame#instruments_panel {{
                background-color: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: 8px;
            }}
        """)

        self._title.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 14px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        # Instrument labels
        for label in self.findChildren(QLabel, "instrument_label"):
            label.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_secondary};
                    font-family: {font_family};
                    font-size: 11px;
                    border: none;
                    background: transparent;
                }}
            """)


class DroneMetricsPanel(QFrame):
    """Panel showing drone-specific metrics."""

    def __init__(
        self,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("drone_metrics")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        # Header
        self._title = QLabel("Drone Status")
        self._title.setObjectName("panel_title")
        layout.addWidget(self._title)

        # Battery
        battery_section = QVBoxLayout()
        battery_section.setSpacing(4)

        battery_header = QHBoxLayout()
        battery_label = QLabel("Battery")
        battery_label.setObjectName("metric_label")
        self._battery_value = QLabel("78%")
        self._battery_value.setObjectName("metric_value")
        battery_header.addWidget(battery_label)
        battery_header.addStretch()
        battery_header.addWidget(self._battery_value)
        battery_section.addLayout(battery_header)

        self._battery_bar = QProgressBar()
        self._battery_bar.setObjectName("battery_bar")
        self._battery_bar.setRange(0, 100)
        self._battery_bar.setValue(78)
        self._battery_bar.setTextVisible(False)
        self._battery_bar.setFixedHeight(8)
        battery_section.addWidget(self._battery_bar)

        layout.addLayout(battery_section)

        # Metrics grid
        metrics_grid = QGridLayout()
        metrics_grid.setSpacing(12)

        # Speed
        speed_layout = QVBoxLayout()
        speed_label = QLabel("Speed")
        speed_label.setObjectName("metric_label")
        self._speed_value = QLabel("12.5 m/s")
        self._speed_value.setObjectName("metric_value")
        speed_layout.addWidget(speed_label)
        speed_layout.addWidget(self._speed_value)
        metrics_grid.addLayout(speed_layout, 0, 0)

        # Altitude
        altitude_layout = QVBoxLayout()
        altitude_label = QLabel("Altitude")
        altitude_label.setObjectName("metric_label")
        self._altitude_value = QLabel("45.2 m")
        self._altitude_value.setObjectName("metric_value")
        altitude_layout.addWidget(altitude_label)
        altitude_layout.addWidget(self._altitude_value)
        metrics_grid.addLayout(altitude_layout, 0, 1)

        # Flight time
        flight_layout = QVBoxLayout()
        flight_label = QLabel("Flight Time")
        flight_label.setObjectName("metric_label")
        self._flight_value = QLabel("08:32")
        self._flight_value.setObjectName("metric_value")
        flight_layout.addWidget(flight_label)
        flight_layout.addWidget(self._flight_value)
        metrics_grid.addLayout(flight_layout, 1, 0)

        # Distance
        distance_layout = QVBoxLayout()
        distance_label = QLabel("Distance")
        distance_label.setObjectName("metric_label")
        self._distance_value = QLabel("125 m")
        self._distance_value.setObjectName("metric_value")
        distance_layout.addWidget(distance_label)
        distance_layout.addWidget(self._distance_value)
        metrics_grid.addLayout(distance_layout, 1, 1)

        layout.addLayout(metrics_grid)
        layout.addStretch()

    def update_telemetry(self, data: TelemetryData) -> None:
        """Update displays with telemetry data."""
        self._battery_value.setText(f"{data.battery_level}%")
        self._battery_bar.setValue(data.battery_level)
        self._speed_value.setText(f"{data.speed:.1f} m/s")
        self._altitude_value.setText(f"{data.altitude:.1f} m")

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to metrics panel."""
        self.setStyleSheet(f"""
            QFrame#drone_metrics {{
                background-color: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: 8px;
            }}
        """)

        self._title.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 14px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        # All metric labels
        for label in self.findChildren(QLabel, "metric_label"):
            label.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_secondary};
                    font-family: {font_family};
                    font-size: 13px;
                    border: none;
                    background: transparent;
                }}
            """)

        # All metric values
        for label in self.findChildren(QLabel, "metric_value"):
            label.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_color};
                    font-family: {font_family};
                    font-size: 20px;
                    font-weight: 600;
                    border: none;
                    background: transparent;
                }}
            """)

        # Battery bar
        self._battery_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: {colors.bg_color};
                border: none;
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {colors.success_color};
                border-radius: 4px;
            }}
        """)


class TelemetryDataPanel(QFrame):
    """Panel showing raw telemetry data."""

    def __init__(
        self,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("telemetry_panel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Header
        self._title = QLabel("Telemetry Data")
        self._title.setObjectName("panel_title")
        layout.addWidget(self._title)

        # Data rows
        self._data_rows = {}

        data_items = [
            ("Roll", "roll", "0.0"),
            ("Pitch", "pitch", "0.0"),
            ("Yaw", "yaw", "0.0"),
            ("Heading", "heading", "0"),
            ("GPS Sats", "gps_sats", "12"),
            ("Signal", "signal", "95%"),
        ]

        for label, key, default in data_items:
            row = self._create_data_row(label, default)
            self._data_rows[key] = row

        layout.addStretch()

    def _create_data_row(self, label: str, value: str) -> dict:
        """Create a data display row."""
        parent_layout = self.layout()

        row_layout = QHBoxLayout()
        row_layout.setSpacing(8)

        label_widget = QLabel(label)
        label_widget.setObjectName("data_label")
        row_layout.addWidget(label_widget)

        row_layout.addStretch()

        value_widget = QLabel(value)
        value_widget.setObjectName("data_value")
        row_layout.addWidget(value_widget)

        if isinstance(parent_layout, QVBoxLayout):
            parent_layout.addLayout(row_layout)

        return {
            "label": label_widget,
            "value": value_widget,
        }

    def update_telemetry(self, data: TelemetryData) -> None:
        """Update displays with telemetry data."""
        if "roll" in self._data_rows:
            self._data_rows["roll"]["value"].setText(f"{data.roll:.1f}")
        if "pitch" in self._data_rows:
            self._data_rows["pitch"]["value"].setText(f"{data.pitch:.1f}")
        if "yaw" in self._data_rows:
            self._data_rows["yaw"]["value"].setText(f"{data.yaw:.1f}")
        if "heading" in self._data_rows:
            self._data_rows["heading"]["value"].setText(f"{data.heading:.0f}")
        if "signal" in self._data_rows:
            self._data_rows["signal"]["value"].setText(f"{data.signal_strength}%")

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to telemetry panel."""
        self.setStyleSheet(f"""
            QFrame#telemetry_panel {{
                background-color: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: 8px;
            }}
        """)

        self._title.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 14px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        # Data labels
        for label in self.findChildren(QLabel, "data_label"):
            label.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_secondary};
                    font-family: {font_family};
                    font-size: 14px;
                    border: none;
                    background: transparent;
                }}
            """)

        # Data values
        for label in self.findChildren(QLabel, "data_value"):
            label.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_color};
                    font-family: {font_family};
                    font-size: 14px;
                    font-weight: 600;
                    border: none;
                    background: transparent;
                }}
            """)


class DronePage(QWidget):
    """Drone monitoring page."""

    def __init__(
        self,
        theme_manager: ThemeManager,
        platform_detector: PlatformDetector,
        system_monitor: SystemMonitorService,
        telemetry_service: TelemetryService,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.theme_manager = theme_manager
        self.platform_detector = platform_detector
        self.system_monitor = system_monitor
        self.telemetry_service = telemetry_service

        self._setup_ui()
        self._connect_signals()
        self._apply_theme()

    def _setup_ui(self) -> None:
        """Setup drone page UI."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setObjectName("drone_scroll")

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(20)

        # Page header
        header = QHBoxLayout()

        title_section = QVBoxLayout()
        title_section.setSpacing(4)

        self._page_title = QLabel("Drone")
        self._page_title.setObjectName("page_title")
        title_section.addWidget(self._page_title)

        self._page_subtitle = QLabel("Drone status, telemetry, and flight instruments")
        self._page_subtitle.setObjectName("page_subtitle")
        title_section.addWidget(self._page_subtitle)

        header.addLayout(title_section)
        header.addStretch()

        # Status indicator
        self._drone_status = StatusCard("Status", "Connected", True)
        header.addWidget(self._drone_status)

        content_layout.addLayout(header)

        # Main content grid
        main_grid = QHBoxLayout()
        main_grid.setSpacing(20)

        # Left column (camera + flight instruments)
        left_column = QVBoxLayout()
        left_column.setSpacing(16)

        # Drone camera
        self._drone_camera = DroneCameraWidget()
        left_column.addWidget(self._drone_camera)

        # Flight instruments
        self._instruments_panel = FlightInstrumentsPanel(self.telemetry_service)
        left_column.addWidget(self._instruments_panel)

        main_grid.addLayout(left_column, 2)

        # Right column (metrics + telemetry data)
        right_column = QVBoxLayout()
        right_column.setSpacing(16)

        # Drone metrics
        self._metrics_panel = DroneMetricsPanel()
        right_column.addWidget(self._metrics_panel)

        # Telemetry data
        self._telemetry_panel = TelemetryDataPanel()
        right_column.addWidget(self._telemetry_panel)

        right_column.addStretch()

        main_grid.addLayout(right_column, 1)

        content_layout.addLayout(main_grid, 1)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

    def _connect_signals(self) -> None:
        """Connect signals."""
        self.theme_manager.theme_changed.connect(self._apply_theme)
        self.telemetry_service.data_updated.connect(self._update_telemetry)

    def _update_telemetry(self, data: TelemetryData) -> None:
        """Update all displays with telemetry data."""
        self._metrics_panel.update_telemetry(data)
        self._telemetry_panel.update_telemetry(data)

    def _apply_theme(self, colors: Optional[ColorScheme] = None) -> None:
        """Apply theme to drone page."""
        if colors is None:
            colors = self.theme_manager.get_current_colors()

        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()

        self.setStyleSheet(f"""
            QWidget {{
                background-color: {colors.bg_color};
            }}
            QScrollArea#drone_scroll {{
                background-color: transparent;
                border: none;
            }}
        """)

        self._page_title.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 24px;
                font-weight: 700;
                border: none;
                background: transparent;
            }}
        """)

        self._page_subtitle.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_secondary};
                font-family: {font_family};
                font-size: 13px;
                border: none;
                background: transparent;
            }}
        """)

        # Apply to components
        self._drone_status.apply_theme(colors, border_radius)
        self._drone_camera.apply_theme(colors, font_family)
        self._instruments_panel.apply_theme(colors, font_family)
        self._metrics_panel.apply_theme(colors, font_family)
        self._telemetry_panel.apply_theme(colors, font_family)
