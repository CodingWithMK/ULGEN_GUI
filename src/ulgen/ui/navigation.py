"""Navigation sidebar for the ULGEN GUI application.

This module contains the sidebar navigation with exact styling and functionality
from the original ulgen_ui_test.py application.

Extracted from the original create_side_menu() method to maintain 100%
visual and functional compatibility.
"""

from typing import Callable, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QMenu, QSizePolicy
)
from PySide6.QtCore import Qt, Signal, QPoint
from PySide6.QtGui import QFont, QAction, QCursor

from ulgen.core.theme import ThemeManager, ColorScheme, ThemeType
from ulgen.utils.platform import PlatformDetector


def make_icon_button(icon_text: str, color: str = "white", bg_color: str = "#333333") -> QPushButton:
    """Create an icon button with exact styling from original.
    
    Args:
        icon_text: Icon text/emoji to display
        color: Text color
        bg_color: Background color
        
    Returns:
        Configured QPushButton
    """
    btn = QPushButton(icon_text)
    btn.setFont(QFont("Arial", 20, QFont.Bold))
    btn.setFixedSize(48, 48)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(f"""
        QPushButton {{
            background-color: {bg_color};
            color: {color};
            border-radius: 16px;
            border: none;
        }}
        QPushButton:hover {{
            background-color: #ffe082;
            color: #333;
        }}
    """)
    return btn


class NavigationSidebar(QWidget):
    """Navigation sidebar with theme switching and page navigation.
    
    This class is a direct port of the original create_side_menu() functionality,
    providing the 80px wide sidebar with all navigation and theme controls.
    
    Features:
    - Exact 80px width matching original
    - Icon buttons for navigation (drone, etc.)
    - Theme switching menu with light/dark/system options
    - Power button
    - Theme-aware styling
    """
    
    # Signals
    page_requested = Signal(int)  # page_index
    theme_change_requested = Signal(str)  # theme_name
    
    def __init__(self, theme_manager: ThemeManager, platform_detector: PlatformDetector, parent: Optional[QWidget] = None) -> None:
        """Initialize navigation sidebar.
        
        Args:
            theme_manager: Theme manager instance
            platform_detector: Platform detector instance  
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.platform_detector = platform_detector
        
        # Setup sidebar UI
        self._setup_ui()
        
        # Connect theme manager signals
        if self.theme_manager:
            self.theme_manager.theme_changed.connect(self._on_theme_changed)
    
    def _setup_ui(self) -> None:
        """Setup the sidebar user interface."""
        # Set fixed width to match original (80px)
        self.setFixedWidth(80)
        
        # Create main layout
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 20, 0, 20)
        self.layout.setSpacing(20)
        self.layout.setAlignment(Qt.AlignHCenter)
        
        # Create navigation buttons
        self._create_navigation_buttons()
        
        # Add stretch to push bottom buttons down
        self.layout.addStretch()
        
        # Create bottom control buttons
        self._create_control_buttons()
        
        # Apply initial theme
        self._apply_theme()
    
    def _create_navigation_buttons(self) -> None:
        """Create the main navigation buttons."""
        colors = self.theme_manager.get_current_colors()
        
        # Drone button - navigates to drone telemetry page (index 1)
        self.drone_btn = make_icon_button("🛸", colors.primary_color, colors.bg_color)
        self.drone_btn.clicked.connect(lambda: self.page_requested.emit(1))
        
        # Other navigation buttons (future expansion)
        self.data_btn = make_icon_button("🟦", colors.gray_color, colors.bg_color)
        self.signal_btn = make_icon_button("📡", colors.accent_color, colors.bg_color)
        self.wheel_btn = make_icon_button("🛞", colors.info_color, colors.bg_color)
        
        # Add to layout
        self.layout.addWidget(self.drone_btn)
        self.layout.addWidget(self.data_btn)
        self.layout.addWidget(self.signal_btn)
        self.layout.addWidget(self.wheel_btn)
    
    def _create_control_buttons(self) -> None:
        """Create the bottom control buttons."""
        colors = self.theme_manager.get_current_colors()
        
        # Power button
        self.power_btn = make_icon_button("🔋", colors.primary_color, colors.bg_color)
        
        # Theme switching button
        self.theme_btn = make_icon_button("🎨", colors.gray_color, colors.bg_color)
        self.theme_btn.setContextMenuPolicy(Qt.CustomContextMenu)
        self.theme_btn.customContextMenuRequested.connect(self._show_theme_menu)
        self.theme_btn.clicked.connect(self._show_theme_menu_from_click)
        
        # Add to layout
        self.layout.addWidget(self.power_btn)
        self.layout.addWidget(self.theme_btn)
    
    def _show_theme_menu_from_click(self) -> None:
        """Show theme menu when button is clicked."""
        sender = self.sender()
        if sender:
            pos = sender.mapToGlobal(sender.rect().bottomLeft())
            self._show_theme_menu(pos)
    
    def _show_theme_menu(self, position: Optional[QPoint] = None) -> None:
        """Show the theme selection menu.
        
        Args:
            position: Position to show menu at
        """
        colors = self.theme_manager.get_current_colors()
        border_radius = self.platform_detector.get_border_radius()
        
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {colors.card_color};
                color: {colors.text_color};
                border: 1px solid {colors.card_border};
                border-radius: {border_radius};
                padding: 5px;
            }}
            QMenu::item {{
                padding: 5px 25px 5px 25px;
                border-radius: 3px;
                border: none;
            }}
            QMenu::item:selected {{
                background-color: {colors.accent_color};
                color: white;
            }}
        """)
        
        # Create theme options
        system_action = QAction("System Theme", self)
        light_action = QAction("Light Theme", self)
        dark_action = QAction("Dark Theme", self)
        
        # Mark current theme as checked
        current_theme = self.theme_manager.current_theme
        if current_theme == "system":
            system_action.setCheckable(True)
            system_action.setChecked(True)
        elif current_theme == "light":
            light_action.setCheckable(True)
            light_action.setChecked(True)
        else:
            dark_action.setCheckable(True)
            dark_action.setChecked(True)
        
        # Add actions to menu
        menu.addAction(system_action)
        menu.addAction(light_action)
        menu.addAction(dark_action)
        
        # Connect actions
        system_action.triggered.connect(lambda: self._change_theme("system"))
        light_action.triggered.connect(lambda: self._change_theme("light"))
        dark_action.triggered.connect(lambda: self._change_theme("dark"))
        
        # Show menu
        if position:
            menu.exec(position)
        else:
            menu.exec(QCursor.pos())
    
    def _change_theme(self, theme: str) -> None:
        """Handle theme change request.
        
        Args:
            theme: Theme name to switch to
        """
        if self.theme_manager.current_theme != theme:
            self.theme_manager.set_theme(theme)
            self.theme_change_requested.emit(theme)
    
    def _on_theme_changed(self, colors: ColorScheme) -> None:
        """Handle theme change event.
        
        Args:
            colors: New color scheme
        """
        self._apply_theme()
    
    def _apply_theme(self) -> None:
        """Apply current theme to sidebar styling."""
        colors = self.theme_manager.get_current_colors()
        
        # Update sidebar background and border
        self.setStyleSheet(f"""
            NavigationSidebar {{
                background: {colors.bg_color}; 
                border-right: 1px solid {colors.card_border};
            }}
        """)
        
        # Update button colors
        if hasattr(self, 'drone_btn'):
            self._update_button_colors()
    
    def _update_button_colors(self) -> None:
        """Update all button colors for current theme."""
        colors = self.theme_manager.get_current_colors()
        
        # Navigation buttons
        self.drone_btn.setStyleSheet(self._get_button_style("🛸", colors.primary_color, colors.bg_color))
        self.data_btn.setStyleSheet(self._get_button_style("🟦", colors.gray_color, colors.bg_color))
        self.signal_btn.setStyleSheet(self._get_button_style("📡", colors.accent_color, colors.bg_color))
        self.wheel_btn.setStyleSheet(self._get_button_style("🛞", colors.info_color, colors.bg_color))
        
        # Control buttons
        self.power_btn.setStyleSheet(self._get_button_style("🔋", colors.primary_color, colors.bg_color))
        self.theme_btn.setStyleSheet(self._get_button_style("🎨", colors.gray_color, colors.bg_color))
    
    def _get_button_style(self, icon: str, color: str, bg_color: str) -> str:
        """Get button stylesheet string.
        
        Args:
            icon: Button icon text
            color: Text color
            bg_color: Background color
            
        Returns:
            CSS stylesheet string
        """
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: {color};
                border-radius: 16px;
                border: none;
                font: bold 20px Arial;
            }}
            QPushButton:hover {{
                background-color: #ffe082;
                color: #333;
            }}
        """