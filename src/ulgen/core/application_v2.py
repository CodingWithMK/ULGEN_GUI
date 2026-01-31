"""Main application class for the ULGEN v2.1 UI.

A professional, modern desktop interface with sidebar navigation, system navbar,
and pages for Dashboard, Vehicle, Drone, and Settings.
"""

import sys
from typing import Optional

from PySide6.QtWidgets import (
    QMainWindow,
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QFrame,
)
from PySide6.QtCore import Qt

from .theme import ThemeManager, ColorScheme
from ..utils.platform import PlatformDetector
from ..models.telemetry import TelemetryService
from ..services.settings_service import SettingsService
from ..services.system_monitor import SystemMonitorService
from ..ui_v2.components.sidebar import Sidebar
from ..ui_v2.components.system_navbar import SystemInfoNavbar
from ..ui_v2.pages.dashboard_page import DashboardPage
from ..ui_v2.pages.vehicle_page import VehiclePage
from ..ui_v2.pages.drone_page import DronePage
from ..ui_v2.pages.settings_page import SettingsPage


class UlgenApplicationV21(QMainWindow):
    """Main window for the v2.1 UI.

    Features:
    - Sidebar navigation (Dashboard, Vehicle, Drone, Settings)
    - System info navbar (visible on all pages except Dashboard)
    - Live system metrics monitoring
    - Theme support (Light/Dark/System)
    """

    # Page indices matching sidebar
    PAGE_DASHBOARD = 0
    PAGE_VEHICLE = 1
    PAGE_DRONE = 2
    PAGE_SETTINGS = 3

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("ULGEN AI-DRIVEN EXPLORATION v2.1")

        # Initialize services
        self.platform_detector = PlatformDetector()
        self.theme_manager = ThemeManager()
        self.telemetry_service = TelemetryService()
        self.settings_service = SettingsService()
        self.system_monitor = SystemMonitorService()

        self._current_page = self.PAGE_DASHBOARD

        self._setup_ui()
        self._connect_signals()

        # Start services
        interval = int(self.settings_service.get("telemetry_interval_ms", 500))
        self.telemetry_service.start_updates(interval)
        self.system_monitor.start()

    def _setup_ui(self) -> None:
        """Setup the main UI structure."""
        # Window size based on screen
        available_geometry = QApplication.primaryScreen().availableGeometry()
        width = int(available_geometry.width() * 0.9)
        height = int(available_geometry.height() * 0.9)
        self.setGeometry(
            int((available_geometry.width() - width) / 2),
            int((available_geometry.height() - height) / 2),
            width,
            height,
        )

        self.setMinimumSize(1200, 800)

        # Central widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        # Main horizontal layout: sidebar + content
        main_layout = QHBoxLayout(self.central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar(self.theme_manager, self.platform_detector)
        self.sidebar.page_requested.connect(self._switch_page)
        main_layout.addWidget(self.sidebar)

        # Content area (navbar + pages)
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # System info navbar (shown on Vehicle, Drone, Settings - NOT Dashboard)
        self.system_navbar = SystemInfoNavbar(
            self.theme_manager,
            self.platform_detector,
            self.system_monitor,
        )
        content_layout.addWidget(self.system_navbar)

        # Page stack
        self.stacked_widget = QStackedWidget()

        # Create pages
        self.dashboard_page = DashboardPage(
            self.theme_manager,
            self.platform_detector,
            self.system_monitor,
            self.telemetry_service,
        )
        self.vehicle_page = VehiclePage(
            self.theme_manager,
            self.platform_detector,
            self.system_monitor,
            self.telemetry_service,
        )
        self.drone_page = DronePage(
            self.theme_manager,
            self.platform_detector,
            self.system_monitor,
            self.telemetry_service,
        )
        self.settings_page = SettingsPage(
            self.theme_manager,
            self.platform_detector,
        )

        # Add pages to stack
        self.stacked_widget.addWidget(self.dashboard_page)  # 0 - Dashboard
        self.stacked_widget.addWidget(self.vehicle_page)  # 1 - Vehicle
        self.stacked_widget.addWidget(self.drone_page)  # 2 - Drone
        self.stacked_widget.addWidget(self.settings_page)  # 3 - Settings

        content_layout.addWidget(self.stacked_widget, 1)

        main_layout.addWidget(content_area, 1)

        # Initial state: Dashboard (hide navbar on dashboard)
        self._update_navbar_visibility(self.PAGE_DASHBOARD)
        self._apply_platform_theme()

    def _connect_signals(self) -> None:
        """Connect signals to slots."""
        self.theme_manager.theme_changed.connect(self._apply_theme)
        self.settings_service.settings_changed.connect(self._on_setting_changed)

        # Settings page signals
        self.settings_page.theme_changed.connect(self._on_theme_setting_changed)
        self.settings_page.scale_changed.connect(self._on_scale_changed)

    def _switch_page(self, page_index: int) -> None:
        """Switch to the specified page."""
        if page_index == self._current_page:
            return

        self._current_page = page_index
        self.stacked_widget.setCurrentIndex(page_index)
        self._update_navbar_visibility(page_index)

    def _update_navbar_visibility(self, page_index: int) -> None:
        """Show/hide system navbar based on current page.

        Dashboard has its own system panel, so navbar is hidden.
        All other pages show the navbar.
        """
        if page_index == self.PAGE_DASHBOARD:
            self.system_navbar.hide()
        else:
            self.system_navbar.show()

    def _on_theme_setting_changed(self, theme: str) -> None:
        """Handle theme change from settings page."""
        self._apply_platform_theme()

    def _on_scale_changed(self, scale: int) -> None:
        """Handle UI scale change from settings page."""
        # TODO: Implement UI scaling
        pass

    def _on_setting_changed(self, key: str, value: object) -> None:
        """Handle settings changes."""
        if key == "telemetry_interval_ms":
            try:
                interval = int(value)
            except (TypeError, ValueError):
                interval = 500
            self.telemetry_service.stop_updates()
            self.telemetry_service.start_updates(interval)

    def _apply_theme(self, colors: ColorScheme) -> None:
        """Handle theme change signal."""
        self._apply_platform_theme()

    def _apply_platform_theme(self) -> None:
        """Apply current theme to the application."""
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
            QScrollBar:horizontal {{
                border: none;
                background: {colors.card_border};
                height: 8px;
                margin: 0px;
            }}
            QScrollBar::handle:horizontal {{
                background: {colors.gray_color};
                min-width: 20px;
                border-radius: 4px;
            }}
            QScrollBar::add-line, QScrollBar::sub-line {{
                border: none;
                background: none;
            }}
            QWidget {{
                font-family: {font_family};
            }}
            QStackedWidget {{
                background-color: {colors.bg_color};
            }}
        """)

        if hasattr(self, "central_widget"):
            self.central_widget.setStyleSheet(f"background-color: {colors.bg_color};")

    def closeEvent(self, event) -> None:
        """Clean up resources on close."""
        # Stop services
        if self.telemetry_service:
            self.telemetry_service.cleanup()

        if self.system_monitor:
            self.system_monitor.stop()

        event.accept()


def main() -> int:
    """Application entry point."""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = UlgenApplicationV21()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
