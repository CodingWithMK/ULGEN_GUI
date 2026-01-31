"""Dashboard page for UI v2.1.

Main overview page with quick information, camera feed, AI chat, and system info.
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
    QComboBox,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QProgressBar,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from ulgen.core.theme import ThemeManager, ColorScheme
from ulgen.utils.platform import PlatformDetector
from ulgen.services.system_monitor import SystemMonitorService, SystemMetrics
from ulgen.models.telemetry import TelemetryService, TelemetryData
from ulgen.ui_v2.components.cards import Card, TitledCard, MetricCard, StatusCard


class CameraWidget(QFrame):
    """Camera display widget with source selector."""

    def __init__(
        self,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("camera_widget")
        self.setMinimumSize(400, 300)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header with camera selector
        header = QHBoxLayout()
        header.setContentsMargins(12, 8, 12, 8)

        self._title = QLabel("Camera Feed")
        self._title.setObjectName("camera_title")
        header.addWidget(self._title)

        header.addStretch()

        self._camera_selector = QComboBox()
        self._camera_selector.setObjectName("camera_selector")
        self._camera_selector.addItem("Vehicle Camera", 0)
        self._camera_selector.addItem("Drone Camera", 1)
        self._camera_selector.addItem("Thermal Camera", 2)
        self._camera_selector.setFixedWidth(140)
        header.addWidget(self._camera_selector)

        layout.addLayout(header)

        # Video display area
        self._video_frame = QFrame()
        self._video_frame.setObjectName("video_frame")
        self._video_frame.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )

        video_layout = QVBoxLayout(self._video_frame)
        video_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._placeholder = QLabel("No Camera Feed")
        self._placeholder.setObjectName("video_placeholder")
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        video_layout.addWidget(self._placeholder)

        layout.addWidget(self._video_frame, 1)

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to camera widget."""
        self.setStyleSheet(f"""
            QFrame#camera_widget {{
                background-color: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: 8px;
            }}
        """)

        self._title.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 15px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        self._camera_selector.setStyleSheet(f"""
            QComboBox {{
                background-color: {colors.bg_color};
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 13px;
                border: 1px solid {colors.card_border};
                border-radius: 4px;
                padding: 6px 10px;
            }}
            QComboBox:hover {{
                border-color: {colors.primary_color};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {colors.card_color};
                color: {colors.text_color};
                selection-background-color: {colors.primary_color};
                selection-color: #000000;
                border: 1px solid {colors.card_border};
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


class AIAssistantWidget(QFrame):
    """AI Assistant chat widget with model info."""

    message_sent = Signal(str)

    def __init__(
        self,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("ai_widget")
        self.setMinimumHeight(300)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        # Header
        header = QHBoxLayout()

        self._title = QLabel("AI Assistant")
        self._title.setObjectName("ai_title")
        header.addWidget(self._title)

        header.addStretch()

        self._model_label = QLabel("llama-3.2-8b")
        self._model_label.setObjectName("ai_model")
        header.addWidget(self._model_label)

        layout.addLayout(header)

        # Chat display
        self._chat_display = QTextEdit()
        self._chat_display.setObjectName("chat_display")
        self._chat_display.setReadOnly(True)
        self._chat_display.setPlaceholderText(
            "AI Assistant will analyze camera feeds and YOLO detections.\n"
            "Ask questions about the current situation..."
        )
        layout.addWidget(self._chat_display, 1)

        # Input area
        input_layout = QHBoxLayout()
        input_layout.setSpacing(8)

        self._input = QLineEdit()
        self._input.setObjectName("chat_input")
        self._input.setPlaceholderText("Ask about the current situation...")
        self._input.returnPressed.connect(self._send_message)
        input_layout.addWidget(self._input, 1)

        self._send_btn = QPushButton("Send")
        self._send_btn.setObjectName("send_button")
        self._send_btn.clicked.connect(self._send_message)
        self._send_btn.setFixedWidth(60)
        input_layout.addWidget(self._send_btn)

        layout.addLayout(input_layout)

    def _send_message(self) -> None:
        """Send message to AI."""
        text = self._input.text().strip()
        if text:
            self.message_sent.emit(text)
            self._add_message("You", text)
            self._input.clear()
            # Simulate AI response
            self._add_message(
                "AI",
                "Analysis feature coming soon. This will integrate with local LLM for situation assessment.",
            )

    def _add_message(self, sender: str, message: str) -> None:
        """Add message to chat display."""
        self._chat_display.append(f"<b>{sender}:</b> {message}<br>")

    def set_model(self, model_name: str) -> None:
        """Update displayed model name."""
        self._model_label.setText(model_name)

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to AI widget."""
        self.setStyleSheet(f"""
            QFrame#ai_widget {{
                background-color: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: 8px;
            }}
        """)

        self._title.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 16px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        self._model_label.setStyleSheet(f"""
            QLabel {{
                color: {colors.primary_color};
                font-family: {font_family};
                font-size: 12px;
                font-weight: 500;
                background-color: {colors.bg_color};
                border: 1px solid {colors.card_border};
                border-radius: 4px;
                padding: 4px 8px;
            }}
        """)

        self._chat_display.setStyleSheet(f"""
            QTextEdit {{
                background-color: {colors.bg_color};
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 13px;
                border: 1px solid {colors.card_border};
                border-radius: 6px;
                padding: 10px;
            }}
        """)

        self._input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {colors.bg_color};
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 13px;
                border: 1px solid {colors.card_border};
                border-radius: 6px;
                padding: 10px 14px;
            }}
            QLineEdit:focus {{
                border-color: {colors.primary_color};
            }}
        """)

        self._send_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {colors.primary_color};
                color: #000000;
                font-family: {font_family};
                font-size: 13px;
                font-weight: 600;
                border: none;
                border-radius: 6px;
                padding: 10px;
            }}
            QPushButton:hover {{
                background-color: {colors.primary_color}dd;
            }}
            QPushButton:pressed {{
                background-color: {colors.primary_color}aa;
            }}
        """)


class SystemInfoPanel(QFrame):
    """Panel showing system information for dashboard."""

    def __init__(
        self,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("system_panel")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Header
        self._title = QLabel("System Status")
        self._title.setObjectName("panel_title")
        layout.addWidget(self._title)

        # Device info
        self._device = QLabel("Unknown Device")
        self._device.setObjectName("device_name")
        layout.addWidget(self._device)

        layout.addSpacing(8)

        # Metrics
        self._metrics_layout = QVBoxLayout()
        self._metrics_layout.setSpacing(12)

        self._battery_row = self._create_metric_row("Battery", "battery")
        self._cpu_row = self._create_metric_row("CPU Usage", "cpu")
        self._memory_row = self._create_metric_row("Memory", "memory")
        self._disk_row = self._create_metric_row("Disk", "disk")
        self._download_row = self._create_metric_row("Download", "download")
        self._upload_row = self._create_metric_row("Upload", "upload")

        layout.addLayout(self._metrics_layout)
        layout.addStretch()

    def _create_metric_row(self, label: str, key: str) -> dict:
        """Create a metric display row."""
        row_layout = QVBoxLayout()
        row_layout.setSpacing(4)

        header = QHBoxLayout()

        label_widget = QLabel(label)
        label_widget.setObjectName(f"{key}_label")
        header.addWidget(label_widget)

        header.addStretch()

        value_widget = QLabel("--")
        value_widget.setObjectName(f"{key}_value")
        header.addWidget(value_widget)

        row_layout.addLayout(header)

        progress = QProgressBar()
        progress.setObjectName(f"{key}_progress")
        progress.setRange(0, 100)
        progress.setValue(0)
        progress.setTextVisible(False)
        progress.setFixedHeight(6)
        row_layout.addWidget(progress)

        self._metrics_layout.addLayout(row_layout)

        return {
            "label": label_widget,
            "value": value_widget,
            "progress": progress,
        }

    def update_metrics(self, metrics: SystemMetrics) -> None:
        """Update all metric displays."""
        # Battery
        if metrics.battery_percent is not None:
            self._battery_row["value"].setText(f"{metrics.battery_percent}%")
            self._battery_row["progress"].setValue(metrics.battery_percent)
        else:
            self._battery_row["value"].setText("N/A")
            self._battery_row["progress"].setValue(0)

        # CPU
        self._cpu_row["value"].setText(f"{metrics.cpu_percent:.0f}%")
        self._cpu_row["progress"].setValue(int(metrics.cpu_percent))

        # Memory
        self._memory_row["value"].setText(f"{metrics.memory_percent:.0f}%")
        self._memory_row["progress"].setValue(int(metrics.memory_percent))

        # Disk
        self._disk_row["value"].setText(f"{metrics.disk_percent:.0f}%")
        self._disk_row["progress"].setValue(int(metrics.disk_percent))

        # Network
        self._download_row["value"].setText(
            f"{metrics.network_download_speed:.2f} MB/s"
        )
        self._download_row["progress"].setValue(
            min(100, int(metrics.network_download_speed * 10))
        )

        self._upload_row["value"].setText(f"{metrics.network_upload_speed:.2f} MB/s")
        self._upload_row["progress"].setValue(
            min(100, int(metrics.network_upload_speed * 10))
        )

        # Device
        self._device.setText(metrics.device_model)

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to system panel."""
        self.setStyleSheet(f"""
            QFrame#system_panel {{
                background-color: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: 8px;
            }}
        """)

        self._title.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 16px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        self._device.setStyleSheet(f"""
            QLabel {{
                color: {colors.primary_color};
                font-family: {font_family};
                font-size: 14px;
                font-weight: 500;
                border: none;
                background: transparent;
            }}
        """)

        # Style all metric rows
        for row in [
            self._battery_row,
            self._cpu_row,
            self._memory_row,
            self._disk_row,
            self._download_row,
            self._upload_row,
        ]:
            row["label"].setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_secondary};
                    font-family: {font_family};
                    font-size: 13px;
                    border: none;
                    background: transparent;
                }}
            """)
            row["value"].setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_color};
                    font-family: {font_family};
                    font-size: 13px;
                    font-weight: 600;
                    border: none;
                    background: transparent;
                }}
            """)
            row["progress"].setStyleSheet(f"""
                QProgressBar {{
                    background-color: {colors.bg_color};
                    border: none;
                    border-radius: 3px;
                }}
                QProgressBar::chunk {{
                    background-color: {colors.primary_color};
                    border-radius: 3px;
                }}
            """)


class DashboardPage(QWidget):
    """Main dashboard page with quick overview of all systems."""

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
        """Setup dashboard UI."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setObjectName("dashboard_scroll")

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(20)

        # Page header
        header = QHBoxLayout()

        title_section = QVBoxLayout()
        title_section.setSpacing(4)

        self._page_title = QLabel("Dashboard")
        self._page_title.setObjectName("page_title")
        title_section.addWidget(self._page_title)

        self._page_subtitle = QLabel("System overview and quick access")
        self._page_subtitle.setObjectName("page_subtitle")
        title_section.addWidget(self._page_subtitle)

        header.addLayout(title_section)
        header.addStretch()

        content_layout.addLayout(header)

        # Main grid layout
        main_grid = QHBoxLayout()
        main_grid.setSpacing(20)

        # Left column (camera + quick stats + AI)
        left_column = QVBoxLayout()
        left_column.setSpacing(16)

        # Camera widget
        self._camera = CameraWidget()
        left_column.addWidget(self._camera)

        # Quick stats row
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)

        self._vehicle_status = StatusCard("Vehicle", "Connected", True)
        self._drone_status = StatusCard("Drone", "Standby", True)
        self._yolo_card = StatusCard("YOLO Model", "yolov8n", True)

        stats_row.addWidget(self._vehicle_status)
        stats_row.addWidget(self._drone_status)
        stats_row.addWidget(self._yolo_card)

        left_column.addLayout(stats_row)

        # AI Assistant
        self._ai_assistant = AIAssistantWidget()
        left_column.addWidget(self._ai_assistant)

        main_grid.addLayout(left_column, 2)

        # Right column (system info + telemetry summary)
        right_column = QVBoxLayout()
        right_column.setSpacing(16)

        # System info panel
        self._system_panel = SystemInfoPanel()
        right_column.addWidget(self._system_panel)

        # Telemetry summary
        telemetry_frame = QFrame()
        telemetry_frame.setObjectName("telemetry_summary")
        telem_layout = QVBoxLayout(telemetry_frame)
        telem_layout.setContentsMargins(16, 16, 16, 16)
        telem_layout.setSpacing(12)

        telem_title = QLabel("Telemetry Summary")
        telem_title.setObjectName("telem_title")
        telem_layout.addWidget(telem_title)

        # Telemetry metrics
        telem_grid = QGridLayout()
        telem_grid.setSpacing(12)

        self._altitude_card = MetricCard("Altitude", "--", "m")
        self._speed_card = MetricCard("Speed", "--", "km/h")
        self._battery_drone_card = MetricCard("Drone Bat", "--", "%")
        self._signal_card = MetricCard("Signal", "--", "%")

        telem_grid.addWidget(self._altitude_card, 0, 0)
        telem_grid.addWidget(self._speed_card, 0, 1)
        telem_grid.addWidget(self._battery_drone_card, 1, 0)
        telem_grid.addWidget(self._signal_card, 1, 1)

        telem_layout.addLayout(telem_grid)

        right_column.addWidget(telemetry_frame)
        right_column.addStretch()

        main_grid.addLayout(right_column, 1)

        content_layout.addLayout(main_grid, 1)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

    def _connect_signals(self) -> None:
        """Connect signals."""
        self.theme_manager.theme_changed.connect(self._apply_theme)
        self.system_monitor.metrics_updated.connect(self._update_system_metrics)
        self.telemetry_service.data_updated.connect(self._update_telemetry)

    def _update_system_metrics(self, metrics: SystemMetrics) -> None:
        """Update system metrics display."""
        self._system_panel.update_metrics(metrics)

    def _update_telemetry(self, data: TelemetryData) -> None:
        """Update telemetry displays."""
        self._altitude_card.set_value(f"{data.altitude:.1f}")
        self._speed_card.set_value(f"{data.speed:.1f}")
        self._battery_drone_card.set_value(f"{data.battery_level}")
        self._signal_card.set_value(f"{data.signal_strength}")

    def _apply_theme(self, colors: Optional[ColorScheme] = None) -> None:
        """Apply theme to dashboard."""
        if colors is None:
            colors = self.theme_manager.get_current_colors()

        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()

        self.setStyleSheet(f"""
            QWidget {{
                background-color: {colors.bg_color};
            }}
            QScrollArea#dashboard_scroll {{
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
        self._camera.apply_theme(colors, font_family)
        self._ai_assistant.apply_theme(colors, font_family)
        self._system_panel.apply_theme(colors, font_family)

        self._vehicle_status.apply_theme(colors, border_radius)
        self._drone_status.apply_theme(colors, border_radius)
        self._yolo_card.apply_theme(colors, border_radius)

        self._altitude_card.apply_theme(colors, border_radius)
        self._speed_card.apply_theme(colors, border_radius)
        self._battery_drone_card.apply_theme(colors, border_radius)
        self._signal_card.apply_theme(colors, border_radius)

        # Telemetry summary frame
        telem_frame = self.findChild(QFrame, "telemetry_summary")
        if telem_frame:
            telem_frame.setStyleSheet(f"""
                QFrame#telemetry_summary {{
                    background-color: {colors.card_color};
                    border: 1px solid {colors.card_border};
                    border-radius: 8px;
                }}
            """)

        telem_title = self.findChild(QLabel, "telem_title")
        if telem_title:
            telem_title.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_color};
                    font-family: {font_family};
                    font-size: 16px;
                    font-weight: 600;
                    border: none;
                    background: transparent;
                }}
            """)
