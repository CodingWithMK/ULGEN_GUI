"""Responsive card components for the ULGEN GUI application.

This module provides the card-based layout system with theme integration,
matching the exact styling and behavior from the original ResponsiveCard class.

Extracted from the original ulgen_ui_test.py to maintain 100% visual and
functional compatibility with the card-based layout system.
"""

from typing import Optional, Union
from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QWidget, QLayout, QSizePolicy, QLabel
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont

from ...core.theme import ColorScheme


class ResponsiveCard(QFrame):
    """Base responsive card component matching original implementation.
    
    This class is a direct port of the original ResponsiveCard from ulgen_ui_test.py,
    providing the foundation for all card-based layouts in the application.
    
    Features:
    - Expanding size policy for responsive behavior
    - Theme-aware styling with border radius and colors
    - Content management with proper spacing
    - Signal emission for resize events
    """
    
    # Signals
    resized = Signal('QSize')  # Emitted when card is resized
    
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize responsive card.
        
        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        
        # Set size policy for responsive behavior - matches original
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Create main layout with original margins
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(12, 12, 12, 12)  # Matches original
        
        # Store current theme colors for styling updates
        self._current_colors: Optional[ColorScheme] = None
    
    def add_widget(self, widget: QWidget, stretch: int = 0) -> None:
        """Add widget to card layout - matches original method.
        
        Args:
            widget: Widget to add
            stretch: Layout stretch factor
        """
        self.layout.addWidget(widget, stretch)
    
    def add_layout(self, layout: QLayout, stretch: int = 0) -> None:
        """Add layout to card layout - matches original method.
        
        Args:
            layout: Layout to add
            stretch: Layout stretch factor  
        """
        self.layout.addLayout(layout, stretch)
    
    def apply_theme(self, colors: ColorScheme, border_radius: str = "12px") -> None:
        """Apply theme colors to card.
        
        Args:
            colors: Color scheme to apply
            border_radius: Border radius for platform-specific styling
        """
        self._current_colors = colors
        
        # Apply card styling - matches original styling without borders
        self.setStyleSheet(f"""
            QFrame {{
                background: {colors.card_color};
                border-radius: {border_radius};
                border: none;
            }}
        """)
    
    def resizeEvent(self, event) -> None:
        """Handle resize events - matches original implementation."""
        self.resized.emit(event.size())
        super().resizeEvent(event)


class VideoCard(ResponsiveCard):
    """Specialized card for video feed display.
    
    This card is designed to hold video feed widgets with appropriate
    sizing and layout for the main dashboard.
    """
    
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize video card."""
        super().__init__(parent)
        
        # Video cards typically need more space for content
        self.setMinimumSize(400, 300)


class DataCard(ResponsiveCard):
    """Specialized card for data display and analysis information.
    
    This card is designed for displaying accuracy rates, task information,
    and other data-related content.
    """
    
    def __init__(self, title: str = "", subtitle: str = "", parent: Optional[QWidget] = None) -> None:
        """Initialize data card with optional title and subtitle.
        
        Args:
            title: Card title text
            subtitle: Card subtitle text  
            parent: Parent widget
        """
        super().__init__(parent)
        
        # Data cards are typically smaller and more compact
        self.setMinimumSize(200, 150)
        
        # Use existing layout from parent ResponsiveCard
        # Add title if provided
        if title:
            self.title_label = QLabel(title)
            self.title_label.setFont(QFont("Arial", 14, QFont.Bold))
            self.title_label.setAlignment(Qt.AlignCenter)
            self.layout.addWidget(self.title_label)
            
        # Add subtitle if provided
        if subtitle:
            self.subtitle_label = QLabel(subtitle)
            self.subtitle_label.setFont(QFont("Arial", 10))
            self.subtitle_label.setAlignment(Qt.AlignCenter)
            self.layout.addWidget(self.subtitle_label)
    
    def set_widget(self, widget: QWidget) -> None:
        """Add a widget to the card content area.
        
        Args:
            widget: Widget to add to the card
        """
        self.layout.addWidget(widget)


class DatasetsCard(ResponsiveCard):
    """Specialized card for datasets and parameter display.
    
    This card displays dataset parameters like Mode, Intake, Frequency
    and the Sources section.
    """
    
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize datasets card."""
        super().__init__(parent)
        
        # Similar size to data card
        self.setMinimumSize(200, 150)


class AnalysisCard(ResponsiveCard):
    """Specialized card for image analysis tools and preview.
    
    This card contains the image preview area, upload/CNN/settings buttons,
    and the main analyze button.
    """
    
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize analysis card."""
        super().__init__(parent)
        
        # Analysis cards need space for image preview and buttons
        self.setMinimumSize(300, 400)


class InstrumentsCard(ResponsiveCard):
    """Specialized card for flight instruments display.
    
    This card is designed to hold flight instruments like artificial horizon
    and climb indicator in the drone telemetry page.
    """
    
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize instruments card."""
        super().__init__(parent)
        
        # Instruments need adequate space for circular displays
        self.setMinimumSize(400, 250)


class FlightDataCard(ResponsiveCard):
    """Specialized card for flight data displays.
    
    This card holds LCD displays for altitude/speed and progress bars
    for battery/signal strength in the drone telemetry page.
    """
    
    def __init__(self, parent: Optional[QWidget] = None) -> None:
        """Initialize flight data card."""
        super().__init__(parent)
        
        # Flight data cards need space for LCD displays and progress bars
        self.setMinimumSize(300, 200)


def create_card_with_theme(card_type: type, 
                          colors: ColorScheme, 
                          border_radius: str = "12px",
                          parent: Optional[QWidget] = None) -> ResponsiveCard:
    """Factory function to create themed cards.
    
    Args:
        card_type: Type of card to create (ResponsiveCard subclass)
        colors: Color scheme to apply
        border_radius: Border radius for styling
        parent: Parent widget
        
    Returns:
        Themed card instance
    """
    card = card_type(parent)
    card.apply_theme(colors, border_radius)
    return card