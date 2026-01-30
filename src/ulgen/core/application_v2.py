"""Main application class for the ULGEN v2 UI."""

import sys
from typing import Optional

from PySide6.QtWidgets import QMainWindow, QApplication, QWidget, QHBoxLayout, QStackedWidget, QScrollArea, QFrame
from PySide6.QtCore import Qt

from .theme import ThemeManager, ColorScheme
from ..utils.platform import PlatformDetector
from ..models.telemetry import TelemetryService
from ..services.settings_service import SettingsService
from ..ui_v2.navigation import NavigationSidebarV2
from ..ui_v2.pages.vehicle_page import VehiclePage
from ..ui_v2.pages.drone_page import DronePageV2
from ..ui_v2.pages.settings_page import SettingsPage


class UlgenApplicationV2(QMainWindow):
    """Main window for the v2 UI."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("ÜLGEN AI-DRIVEN EXPLORATION — V2 UI")

        self.platform_detector = PlatformDetector()
        self.theme_manager = ThemeManager()
        self.telemetry_service = TelemetryService()
        self.settings_service = SettingsService()

        self._setup_ui()
        self._connect_signals()

        interval = int(self.settings_service.get("telemetry_interval_ms", 500))
        self.telemetry_service.start_updates(interval)

    def _setup_ui(self) -> None:
        available_geometry = QApplication.primaryScreen().availableGeometry()
        width = int(available_geometry.width() * 0.9)
        height = int(available_geometry.height() * 0.9)
        self.setGeometry(
            int((available_geometry.width() - width) / 2),
            int((available_geometry.height() - height) / 2),
            width,
            height,
        )

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.setCentralWidget(self.scroll_area)

        self.central_widget = QWidget()
        colors = self.theme_manager.get_current_colors()
        self.central_widget.setStyleSheet(f"background-color: {colors.bg_color};")
        self.scroll_area.setWidget(self.central_widget)

        main_layout = QHBoxLayout(self.central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = NavigationSidebarV2(self.theme_manager, self.platform_detector)
        self.sidebar.page_requested.connect(self._switch_page)
        self.sidebar.theme_change_requested.connect(self._handle_theme_change)
        main_layout.addWidget(self.sidebar)

        self.stacked_widget = QStackedWidget()

        self.vehicle_page = VehiclePage(self.theme_manager, self.platform_detector, self.telemetry_service)
        self.drone_page = DronePageV2(self.theme_manager, self.platform_detector, self.telemetry_service)
        self.settings_page = SettingsPage(self.theme_manager, self.platform_detector, self.settings_service)

        self.drone_page.back_to_vehicle_requested.connect(lambda: self._switch_page(0))

        self.stacked_widget.addWidget(self.vehicle_page)  # 0
        self.stacked_widget.addWidget(self.drone_page)    # 1
        self.stacked_widget.addWidget(self.settings_page) # 2

        main_layout.addWidget(self.stacked_widget, 1)

        self._apply_platform_theme()
        self.resizeEvent = self._on_resize

        # Apply stored camera selection on boot
        self._apply_video_device(int(self.settings_service.get("video_device", 0)))

    def _connect_signals(self) -> None:
        self.theme_manager.theme_changed.connect(self._apply_theme)
        self.settings_service.settings_changed.connect(self._on_setting_changed)

    def _switch_page(self, page_index: int) -> None:
        self.stacked_widget.setCurrentIndex(page_index)

    def _handle_theme_change(self, theme: str) -> None:
        self._apply_platform_theme()

    def _on_setting_changed(self, key: str, value: object) -> None:
        if key == "telemetry_interval_ms":
            try:
                interval = int(value)
            except (TypeError, ValueError):
                interval = 500
            self.telemetry_service.stop_updates()
            self.telemetry_service.start_updates(interval)
        elif key == "video_device":
            try:
                self._apply_video_device(int(value))
            except (TypeError, ValueError):
                pass

    def _apply_video_device(self, camera_id: int) -> None:
        for page in (self.vehicle_page, self.drone_page):
            widget = getattr(page, "vehicle_video", None) or getattr(page, "drone_video", None)
            if widget and hasattr(widget, "camera_selector"):
                idx = widget.camera_selector.findData(camera_id)
                if idx >= 0:
                    widget.camera_selector.setCurrentIndex(idx)

    def _on_resize(self, event) -> None:
        super().resizeEvent(event)

    def _apply_theme(self, colors: ColorScheme) -> None:
        self._apply_platform_theme()

    def _apply_platform_theme(self) -> None:
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()

        self.setStyleSheet(f"""
            QMainWindow {{
                background: {colors.bg_color};
            }}
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                border: none;
            }}
            QPushButton {{
                font-family: {font_family};
                font-weight: bold;
                border: none;
            }}
            QScrollArea {{
                border: none;
                background: transparent;
            }}
            QScrollBar:vertical {{
                border: none;
                background: {colors.card_border};
                width: 8px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {colors.gray_color};
                min-height: 20px;
                border-radius: 4px;
            }}
            QWidget {{
                font-family: {font_family};
                border: none;
            }}
            QFrame {{
                border: none;
            }}
            QLCDNumber {{
                border: none;
                color: {colors.primary_color};
            }}
        """)

        if hasattr(self, "central_widget"):
            self.central_widget.setStyleSheet(f"background-color: {colors.bg_color};")

    def closeEvent(self, event) -> None:
        if self.telemetry_service:
            self.telemetry_service.cleanup()

        try:
            if hasattr(self, "vehicle_page") and hasattr(self.vehicle_page, "vehicle_video"):
                self.vehicle_page.vehicle_video.cleanup_resources()
            if hasattr(self, "drone_page") and hasattr(self.drone_page, "drone_video"):
                self.drone_page.drone_video.cleanup_resources()
        except Exception:
            pass

        event.accept()


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = UlgenApplicationV2()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
