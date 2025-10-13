"""Platform detection utilities.

This module provides platform-aware functionality for the ULGEN GUI application,
handling OS-specific font families, styling, and behavior differences.
"""

import platform
from typing import Tuple


class PlatformDetector:
    """Detects operating system and provides platform-specific configurations.
    
    This class encapsulates platform-specific behavior that was originally
    embedded in the main application class.
    """
    
    def __init__(self) -> None:
        """Initialize platform detector."""
        self.platform_name = platform.system()
    
    def get_font_family(self) -> str:
        """Get platform-appropriate font family.
        
        Returns:
            Font family string for the current platform
        """
        if self.platform_name == "Darwin":  # macOS
            return "SF Pro Display, -apple-system"
        elif self.platform_name == "Windows":
            return "Segoe UI"
        else:  # Linux and others
            return "Ubuntu, Noto Sans"
    
    def get_border_radius(self) -> str:
        """Get platform-appropriate border radius.
        
        Returns:
            Border radius string for the current platform
        """
        if self.platform_name == "Darwin":  # macOS
            return "12px"
        elif self.platform_name == "Windows":
            return "8px"
        else:  # Linux and others
            return "10px"
    
    def is_macos(self) -> bool:
        """Check if running on macOS."""
        return self.platform_name == "Darwin"
    
    def is_windows(self) -> bool:
        """Check if running on Windows."""
        return self.platform_name == "Windows"
    
    def is_linux(self) -> bool:
        """Check if running on Linux."""
        return self.platform_name == "Linux"
    
    def get_platform_info(self) -> Tuple[str, str, str]:
        """Get complete platform information.
        
        Returns:
            Tuple of (platform_name, font_family, border_radius)
        """
        return (
            self.platform_name,
            self.get_font_family(),
            self.get_border_radius()
        )