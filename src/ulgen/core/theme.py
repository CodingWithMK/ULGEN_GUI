"""Theme management system for the ULGEN GUI application.

This module provides comprehensive theme management with platform-aware color schemes,
persistent theme settings, and real-time theme switching capabilities.

Extracted from the original UlgenDashboard.ThemeManager class to maintain 100% 
functional compatibility.
"""

from dataclasses import dataclass
from typing import Dict, Any
from PySide6.QtCore import QSettings, Signal, QObject
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPalette

from ..utils.platform import PlatformDetector


@dataclass(frozen=True)
class ColorScheme:
    """Immutable color scheme data structure.
    
    Contains all color definitions for consistent theming across the application.
    Colors are exactly as defined in the original ThemeManager.get_colors() method.
    """
    # Core colors
    bg_color: str
    card_color: str
    card_border: str
    text_color: str
    text_secondary: str
    
    # Accent colors
    primary_color: str
    accent_color: str
    gray_color: str
    
    # Status colors  
    success_color: str
    warning_color: str
    danger_color: str
    info_color: str
    
    # Special colors
    preview_bg: str


class ThemeType:
    """Theme type constants - matches original ThemeManager constants."""
    LIGHT = "light"
    DARK = "dark" 
    SYSTEM = "system"


class ThemeManager(QObject):
    """Theme management system with platform awareness and persistence.
    
    This class is a direct port of the original ThemeManager class, maintaining
    100% compatibility with the original color schemes and behavior.
    """
    
    # Signals
    theme_changed = Signal(ColorScheme)  # Emitted when theme changes
    
    def __init__(self) -> None:
        """Initialize theme manager with settings persistence."""
        super().__init__()
        self.settings = QSettings("ULGEN", "Dashboard")
        self.platform_detector = PlatformDetector()
        self.current_theme = self.settings.value("theme", ThemeType.SYSTEM)
        
    def get_theme(self) -> str:
        """Get current effective theme (resolves SYSTEM theme).
        
        Returns:
            Current theme string: 'light' or 'dark'
        """
        if self.current_theme == ThemeType.SYSTEM:
            # Detect system theme - matches original logic exactly
            palette = QApplication.palette()
            if palette.color(QPalette.Window).lightness() < 128:
                return ThemeType.DARK
            return ThemeType.LIGHT
        return self.current_theme
    
    def set_theme(self, theme: str) -> None:
        """Set and persist theme setting.
        
        Args:
            theme: Theme type (light/dark/system)
        """
        if theme in [ThemeType.LIGHT, ThemeType.DARK, ThemeType.SYSTEM]:
            self.current_theme = theme
            self.settings.setValue("theme", theme)
            # Emit signal with new color scheme
            self.theme_changed.emit(self.get_current_colors())
    
    def get_current_colors(self) -> ColorScheme:
        """Get current color scheme for active theme and platform.
        
        Returns:
            ColorScheme object with all themed colors
        """
        return self.get_colors(self.platform_detector.platform_name)
    
    def get_colors(self, platform_name: str) -> ColorScheme:
        """Get color scheme for specified platform and current theme.
        
        This method is a direct port of the original ThemeManager.get_colors()
        method, maintaining exact color values and platform-specific variations.
        
        Args:
            platform_name: Platform name (Darwin/Windows/Linux)
            
        Returns:
            ColorScheme with platform and theme appropriate colors
        """
        theme = self.get_theme()
        
        if theme == ThemeType.DARK:
            # Dark theme colors - exactly as in original
            return ColorScheme(
                bg_color="#212121",
                card_color="#2D2D2D",
                card_border="#3D3D3D",
                text_color="#E0E0E0",
                text_secondary="#9E9E9E",
                primary_color="#FFB300",
                accent_color="#BA68C8",
                gray_color="#9E9E9E",
                success_color="#66BB6A",
                warning_color="#FFA726",
                danger_color="#EF5350",
                info_color="#42A5F5",
                preview_bg="#212121"
            )
        else:
            # Light theme colors with platform-specific variations
            if platform_name == "Darwin":  # macOS
                return ColorScheme(
                    bg_color="#F6F6F6",
                    card_color="#FFFFFF",
                    card_border="#E5E5E5",
                    text_color="#333333",
                    text_secondary="#757575",
                    primary_color="#FFB300",
                    accent_color="#AB47BC",
                    gray_color="#757575",
                    success_color="#43A047",
                    warning_color="#FB8C00",
                    danger_color="#E53935",
                    info_color="#1E88E5",
                    preview_bg="#ebeefb"
                )
            elif platform_name == "Windows":
                return ColorScheme(
                    bg_color="#F0F0F0",
                    card_color="#FFFFFF",
                    card_border="#E0E0E0",
                    text_color="#333333",
                    text_secondary="#757575",
                    primary_color="#FFB300",
                    accent_color="#AB47BC",
                    gray_color="#757575",
                    success_color="#43A047",
                    warning_color="#FB8C00",
                    danger_color="#E53935",
                    info_color="#1E88E5",
                    preview_bg="#ebeefb"
                )
            else:  # Linux and others
                return ColorScheme(
                    bg_color="#F5F5F5",
                    card_color="#FFFFFF",
                    card_border="#DDDDDD",
                    text_color="#333333",
                    text_secondary="#757575",
                    primary_color="#FFB300",
                    accent_color="#AB47BC",
                    gray_color="#757575",
                    success_color="#43A047",
                    warning_color="#FB8C00",
                    danger_color="#E53935",
                    info_color="#1E88E5",
                    preview_bg="#ebeefb"
                )
    
    def get_theme_menu_data(self) -> Dict[str, Any]:
        """Get theme menu configuration data.
        
        Returns:
            Dictionary with current theme and available options
        """
        return {
            "current_theme": self.current_theme,
            "themes": {
                ThemeType.SYSTEM: "System Theme",
                ThemeType.LIGHT: "Light Theme", 
                ThemeType.DARK: "Dark Theme"
            }
        }