"""Main application class for the ULGEN GUI.

This module contains the main application orchestrator that coordinates all
components and manages the application lifecycle with complete UI integration.
"""

import sys
from typing import Optional
from PySide6.QtWidgets import (
    QMainWindow, QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QStackedWidget, QScrollArea, QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from .theme import ThemeManager, ColorScheme
from ..utils.platform import PlatformDetector
from ..models.telemetry import TelemetryService, TelemetryData
from ..ui.navigation import NavigationSidebar
from ..ui.pages.main_page import MainPage
from ..ui.pages.drone_page import DronePage


class UlgenApplication(QMainWindow):
    """Main application window for ULGEN GUI.
    
    This class orchestrates the entire application exactly as the original,
    with sidebar navigation, stacked pages, and complete UI integration.
    """
    
    def __init__(self):
        """Initialize the main application window."""
        super().__init__()
        self.setWindowTitle("ÜLGEN AI-DRIVEN EXPLORATION")
        
        # Initialize core services
        self.platform_detector = PlatformDetector()
        self.theme_manager = ThemeManager()
        self.telemetry_service = TelemetryService()
        
        # Setup UI and connections
        self._setup_ui()
        self._connect_signals()
        
        # Start telemetry simulation matching original 500ms interval
        self.telemetry_service.start_updates(500)
        
    def _setup_ui(self) -> None:
        """Setup the main user interface exactly as original."""
        # Get screen geometry and set window size (90% of screen like original)
        available_geometry = QApplication.primaryScreen().availableGeometry()
        width = int(available_geometry.width() * 0.9)
        height = int(available_geometry.height() * 0.9)
        
        # Center and size window
        self.setGeometry(
            int((available_geometry.width() - width) / 2),
            int((available_geometry.height() - height) / 2),
            width, height
        )
        
        # Create main scroll area for responsiveness (matches original)
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.setCentralWidget(self.scroll_area)
        
        # Create main content widget
        self.central_widget = QWidget()
        colors = self.theme_manager.get_current_colors()
        self.central_widget.setStyleSheet(f"background-color: {colors.bg_color};")
        self.scroll_area.setWidget(self.central_widget)
        
        # Main horizontal layout (sidebar + content)
        main_layout = QHBoxLayout(self.central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create sidebar navigation
        self.sidebar = NavigationSidebar(self.theme_manager, self.platform_detector)
        self.sidebar.page_requested.connect(self._switch_page)
        self.sidebar.theme_change_requested.connect(self._handle_theme_change)
        main_layout.addWidget(self.sidebar)
        
        # Create stacked widget for pages
        self.stacked_widget = QStackedWidget()
        
        # Create main page (index 0)
        self.main_page = MainPage(self.theme_manager, self.platform_detector)
        self.stacked_widget.addWidget(self.main_page)
        
        # Create drone page (index 1) 
        self.drone_page = DronePage(self.theme_manager, self.platform_detector, self.telemetry_service)
        self.drone_page.back_to_main_requested.connect(lambda: self._switch_page(0))
        self.stacked_widget.addWidget(self.drone_page)
        
        # Add stacked widget to layout
        main_layout.addWidget(self.stacked_widget, 1)
        
        # Apply initial theme
        self._apply_platform_theme()
        
        # Setup resize event for responsiveness
        self.resizeEvent = self._on_resize

    def _connect_signals(self) -> None:
        """Connect component signals."""
        if self.theme_manager:
            self.theme_manager.theme_changed.connect(self._apply_theme)
        
        if self.telemetry_service:
            # No need to connect here - pages handle their own telemetry connections
            pass
    
    def _switch_page(self, page_index: int) -> None:
        """Switch to the specified page.
        
        Args:
            page_index: Index of page to switch to (0=main, 1=drone)
        """
        self.stacked_widget.setCurrentIndex(page_index)
    
    def _handle_theme_change(self, theme: str) -> None:
        """Handle theme change from sidebar.
        
        Args:
            theme: Theme name that was changed to
        """
        # Theme manager already updated, just refresh UI
        self._apply_platform_theme()
    
    def _on_resize(self, event) -> None:
        """Handle window resize for responsive behavior.
        
        Args:
            event: Resize event
        """
        # Responsive behavior can be implemented here if needed
        super().resizeEvent(event)
    
    def _apply_theme(self, colors: ColorScheme) -> None:
        """Apply theme colors to the application.
        
        Args:
            colors: Color scheme to apply
        """
        self._apply_platform_theme()
    
    def _apply_platform_theme(self) -> None:
        """Apply platform-specific theme to the entire application."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()
        
        # Apply comprehensive theme matching original application styling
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
        
        # Update central widget background
        if hasattr(self, 'central_widget'):
            self.central_widget.setStyleSheet(f"background-color: {colors.bg_color};")
    
    def closeEvent(self, event) -> None:
        """Handle application close event."""
        # Clean shutdown with proper service cleanup
        if self.telemetry_service:
            self.telemetry_service.cleanup()
            
        # Cleanup pages with video widgets
        try:
            if hasattr(self, 'main_page') and hasattr(self.main_page, 'video_widget'):
                self.main_page.video_widget.cleanup_resources()
            if hasattr(self, 'drone_page') and hasattr(self.drone_page, 'drone_video'):
                self.drone_page.drone_video.cleanup_resources()
        except Exception:
            pass  # Ignore cleanup errors during shutdown
        
        event.accept()


def main() -> int:
    """Main entry point for the ULGEN application.
    
    Returns:
        Application exit code
    """
    # Create application
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Consistent cross-platform appearance
    
    # Create and show main window
    window = UlgenApplication()
    window.show()
    
    # Run application event loop
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())