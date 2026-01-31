"""Vehicle page for UI v2.1.

Vehicle monitoring page with camera, thermal/radar sensors, battery, speed, and map.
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
from PySide6.QtGui import QPainter, QColor, QPen, QBrush

from ulgen.core.theme import ThemeManager, ColorScheme
from ulgen.utils.platform import PlatformDetector
from ulgen.services.system_monitor import SystemMonitorService, SystemMetrics
from ulgen.models.telemetry import TelemetryService, TelemetryData
from ulgen.ui_v2.components.cards import Card, TitledCard, MetricCard, StatusCard


class SensorGauge(QWidget):
    """Circular gauge for sensor data display."""

    def __init__(
        self,
        title: str,
        unit: str = "",
        min_val: float = 0,
        max_val: float = 100,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self._title = title
        self._unit = unit
        self._min = min_val
        self._max = max_val
        self._value = 0.0

        self.setMinimumSize(150, 175)

        self._colors: Optional[ColorScheme] = None
        self._font_family = "Arial"

    def set_value(self, value: float) -> None:
        """Set gauge value."""
        self._value = max(self._min, min(self._max, value))
        self.update()

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to gauge."""
        self._colors = colors
        self._font_family = font_family
        self.update()

    def paintEvent(self, event) -> None:
        """Paint the gauge."""
        if not self._colors:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()

        # Gauge area
        gauge_size = min(width, height - 30)
        gauge_x = (width - gauge_size) // 2
        gauge_y = 5

        center_x = gauge_x + gauge_size // 2
        center_y = gauge_y + gauge_size // 2
        radius = gauge_size // 2 - 10

        # Background arc
        painter.setPen(QPen(QColor(self._colors.card_border), 8))
        painter.drawArc(
            center_x - radius,
            center_y - radius,
            radius * 2,
            radius * 2,
            225 * 16,
            -270 * 16,
        )

        # Value arc
        percentage = (self._value - self._min) / (self._max - self._min)
        arc_angle = int(-270 * percentage)
        painter.setPen(QPen(QColor(self._colors.primary_color), 8))
        painter.drawArc(
            center_x - radius,
            center_y - radius,
            radius * 2,
            radius * 2,
            225 * 16,
            arc_angle * 16,
        )

        # Value text
        painter.setPen(QColor(self._colors.text_color))
        painter.setFont(painter.font())
        font = painter.font()
        font.setPointSize(20)
        font.setBold(True)
        painter.setFont(font)

        value_text = f"{self._value:.1f}"
        text_rect = painter.fontMetrics().boundingRect(value_text)
        painter.drawText(
            center_x - text_rect.width() // 2,
            center_y + text_rect.height() // 4,
            value_text,
        )

        # Unit text
        font.setPointSize(11)
        font.setBold(False)
        painter.setFont(font)
        painter.setPen(QColor(self._colors.text_secondary))
        painter.drawText(
            center_x - painter.fontMetrics().horizontalAdvance(self._unit) // 2,
            center_y + 24,
            self._unit,
        )

        # Title text
        font.setPointSize(12)
        painter.setFont(font)
        painter.drawText(
            center_x - painter.fontMetrics().horizontalAdvance(self._title) // 2,
            height - 5,
            self._title,
        )


class MapWidget(QFrame):
    """Simple map placeholder widget."""

    def __init__(
        self,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("map_widget")
        self.setMinimumSize(250, 250)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        # Header
        self._title = QLabel("Vehicle Location")
        self._title.setObjectName("map_title")
        layout.addWidget(self._title)

        # Coordinates
        self._coords = QLabel("Lat: 41.0082  Lon: 28.9784")
        self._coords.setObjectName("map_coords")
        layout.addWidget(self._coords)

        # Map area placeholder
        self._map_area = QFrame()
        self._map_area.setObjectName("map_area")
        self._map_area.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        map_layout = QVBoxLayout(self._map_area)
        map_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        placeholder = QLabel("Map View\n(Integration pending)")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setObjectName("map_placeholder")
        map_layout.addWidget(placeholder)

        layout.addWidget(self._map_area, 1)

    def set_coordinates(self, lat: float, lon: float) -> None:
        """Update displayed coordinates."""
        self._coords.setText(f"Lat: {lat:.4f}  Lon: {lon:.4f}")

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to map widget."""
        self.setStyleSheet(f"""
            QFrame#map_widget {{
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

        self._coords.setStyleSheet(f"""
            QLabel {{
                color: {colors.primary_color};
                font-family: {font_family};
                font-size: 11px;
                font-weight: 500;
                border: none;
                background: transparent;
            }}
        """)

        self._map_area.setStyleSheet(f"""
            QFrame#map_area {{
                background-color: {colors.bg_color};
                border: 1px solid {colors.card_border};
                border-radius: 6px;
            }}
        """)

        placeholder = self._map_area.findChild(QLabel, "map_placeholder")
        if placeholder:
            placeholder.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_secondary};
                    font-family: {font_family};
                    font-size: 12px;
                    border: none;
                    background: transparent;
                }}
            """)


class CameraFeedWidget(QFrame):
    """Camera feed display widget."""

    def __init__(
        self,
        title: str,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("camera_feed")
        self.setMinimumSize(300, 200)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QHBoxLayout()
        header.setContentsMargins(12, 8, 12, 8)

        self._title = QLabel(title)
        self._title.setObjectName("feed_title")
        header.addWidget(self._title)

        header.addStretch()

        self._status = QLabel("LIVE")
        self._status.setObjectName("feed_status")
        header.addWidget(self._status)

        layout.addLayout(header)

        # Video area
        self._video_area = QFrame()
        self._video_area.setObjectName("video_area")
        self._video_area.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        video_layout = QVBoxLayout(self._video_area)
        video_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._placeholder = QLabel("No Video Feed")
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        video_layout.addWidget(self._placeholder)

        layout.addWidget(self._video_area, 1)

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme."""
        self.setStyleSheet(f"""
            QFrame#camera_feed {{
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

        self._status.setStyleSheet(f"""
            QLabel {{
                color: #ffffff;
                font-family: {font_family};
                font-size: 9px;
                font-weight: 700;
                background-color: {colors.danger_color};
                border-radius: 3px;
                padding: 2px 6px;
            }}
        """)

        self._video_area.setStyleSheet(f"""
            QFrame#video_area {{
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


class VehiclePage(QWidget):
    """Vehicle monitoring page."""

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
        """Setup vehicle page UI."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setObjectName("vehicle_scroll")

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(20)

        # Page header
        header = QHBoxLayout()

        title_section = QVBoxLayout()
        title_section.setSpacing(4)

        self._page_title = QLabel("Vehicle")
        self._page_title.setObjectName("page_title")
        title_section.addWidget(self._page_title)

        self._page_subtitle = QLabel("Vehicle status, sensors, and location")
        self._page_subtitle.setObjectName("page_subtitle")
        title_section.addWidget(self._page_subtitle)

        header.addLayout(title_section)
        header.addStretch()

        # Status indicator
        self._vehicle_status = StatusCard("Status", "Connected", True)
        header.addWidget(self._vehicle_status)

        content_layout.addLayout(header)

        # Main content grid
        main_grid = QHBoxLayout()
        main_grid.setSpacing(20)

        # Left column (cameras + sensors)
        left_column = QVBoxLayout()
        left_column.setSpacing(16)

        # Vehicle camera
        self._vehicle_camera = CameraFeedWidget("Vehicle Camera")
        left_column.addWidget(self._vehicle_camera)

        # Thermal camera
        self._thermal_camera = CameraFeedWidget("Thermal Camera")
        left_column.addWidget(self._thermal_camera)

        main_grid.addLayout(left_column, 2)

        # Center column (sensors + vehicle metrics)
        center_column = QVBoxLayout()
        center_column.setSpacing(16)

        # Sensor panel
        sensor_frame = QFrame()
        sensor_frame.setObjectName("sensor_panel")
        sensor_layout = QVBoxLayout(sensor_frame)
        sensor_layout.setContentsMargins(16, 16, 16, 16)
        sensor_layout.setSpacing(12)

        sensor_title = QLabel("Radar Sensors")
        sensor_title.setObjectName("sensor_title")
        sensor_layout.addWidget(sensor_title)

        sensors_row = QHBoxLayout()
        sensors_row.setSpacing(20)

        self._radar1_gauge = SensorGauge("Front Radar", "m", 0, 50)
        self._radar2_gauge = SensorGauge("Rear Radar", "m", 0, 50)

        sensors_row.addWidget(self._radar1_gauge)
        sensors_row.addWidget(self._radar2_gauge)

        sensor_layout.addLayout(sensors_row)
        center_column.addWidget(sensor_frame)

        # Vehicle metrics
        metrics_frame = QFrame()
        metrics_frame.setObjectName("metrics_panel")
        metrics_layout = QVBoxLayout(metrics_frame)
        metrics_layout.setContentsMargins(16, 16, 16, 16)
        metrics_layout.setSpacing(12)

        metrics_title = QLabel("Vehicle Metrics")
        metrics_title.setObjectName("metrics_title")
        metrics_layout.addWidget(metrics_title)

        # Battery
        battery_layout = QVBoxLayout()
        battery_layout.setSpacing(4)

        battery_header = QHBoxLayout()
        battery_label = QLabel("Battery")
        battery_label.setObjectName("battery_label")
        self._battery_value = QLabel("85%")
        self._battery_value.setObjectName("battery_value")
        battery_header.addWidget(battery_label)
        battery_header.addStretch()
        battery_header.addWidget(self._battery_value)
        battery_layout.addLayout(battery_header)

        self._battery_bar = QProgressBar()
        self._battery_bar.setObjectName("battery_bar")
        self._battery_bar.setRange(0, 100)
        self._battery_bar.setValue(85)
        self._battery_bar.setTextVisible(False)
        self._battery_bar.setFixedHeight(8)
        battery_layout.addWidget(self._battery_bar)

        metrics_layout.addLayout(battery_layout)

        # Speed
        speed_layout = QHBoxLayout()
        speed_label = QLabel("Speed")
        speed_label.setObjectName("speed_label")
        self._speed_value = QLabel("32.5 km/h")
        self._speed_value.setObjectName("speed_value")
        speed_layout.addWidget(speed_label)
        speed_layout.addStretch()
        speed_layout.addWidget(self._speed_value)
        metrics_layout.addLayout(speed_layout)

        # Temperature
        temp_layout = QHBoxLayout()
        temp_label = QLabel("Engine Temp")
        temp_label.setObjectName("temp_label")
        self._temp_value = QLabel("78°C")
        self._temp_value.setObjectName("temp_value")
        temp_layout.addWidget(temp_label)
        temp_layout.addStretch()
        temp_layout.addWidget(self._temp_value)
        metrics_layout.addLayout(temp_layout)

        center_column.addWidget(metrics_frame)
        center_column.addStretch()

        main_grid.addLayout(center_column, 1)

        # Right column (map)
        right_column = QVBoxLayout()
        right_column.setSpacing(16)

        self._map = MapWidget()
        right_column.addWidget(self._map)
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
        """Update vehicle displays with telemetry data."""
        # Use mock data for vehicle-specific values
        self._battery_value.setText(f"{data.battery_level}%")
        self._battery_bar.setValue(data.battery_level)
        self._speed_value.setText(f"{data.speed:.1f} km/h")

        # Radar sensors (simulated)
        import random

        self._radar1_gauge.set_value(random.uniform(5, 25))
        self._radar2_gauge.set_value(random.uniform(8, 30))

    def _apply_theme(self, colors: Optional[ColorScheme] = None) -> None:
        """Apply theme to vehicle page."""
        if colors is None:
            colors = self.theme_manager.get_current_colors()

        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()

        self.setStyleSheet(f"""
            QWidget {{
                background-color: {colors.bg_color};
            }}
            QScrollArea#vehicle_scroll {{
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
        self._vehicle_status.apply_theme(colors, border_radius)
        self._vehicle_camera.apply_theme(colors, font_family)
        self._thermal_camera.apply_theme(colors, font_family)
        self._map.apply_theme(colors, font_family)
        self._radar1_gauge.apply_theme(colors, font_family)
        self._radar2_gauge.apply_theme(colors, font_family)

        # Sensor panel
        sensor_panel = self.findChild(QFrame, "sensor_panel")
        if sensor_panel:
            sensor_panel.setStyleSheet(f"""
                QFrame#sensor_panel {{
                    background-color: {colors.card_color};
                    border: 1px solid {colors.card_border};
                    border-radius: 8px;
                }}
            """)

        sensor_title = self.findChild(QLabel, "sensor_title")
        if sensor_title:
            sensor_title.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_color};
                    font-family: {font_family};
                    font-size: 14px;
                    font-weight: 600;
                    border: none;
                    background: transparent;
                }}
            """)

        # Metrics panel
        metrics_panel = self.findChild(QFrame, "metrics_panel")
        if metrics_panel:
            metrics_panel.setStyleSheet(f"""
                QFrame#metrics_panel {{
                    background-color: {colors.card_color};
                    border: 1px solid {colors.card_border};
                    border-radius: 8px;
                }}
            """)

        metrics_title = self.findChild(QLabel, "metrics_title")
        if metrics_title:
            metrics_title.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_color};
                    font-family: {font_family};
                    font-size: 14px;
                    font-weight: 600;
                    border: none;
                    background: transparent;
                }}
            """)

        # Labels
        for name in ["battery_label", "speed_label", "temp_label"]:
            label = self.findChild(QLabel, name)
            if label:
                label.setStyleSheet(f"""
                    QLabel {{
                        color: {colors.text_secondary};
                        font-family: {font_family};
                        font-size: 14px;
                        border: none;
                        background: transparent;
                    }}
                """)

        # Values
        for name in ["battery_value", "speed_value", "temp_value"]:
            label = self.findChild(QLabel, name)
            if label:
                label.setStyleSheet(f"""
                    QLabel {{
                        color: {colors.text_color};
                        font-family: {font_family};
                        font-size: 18px;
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
