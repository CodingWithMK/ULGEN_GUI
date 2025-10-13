"""Flight instruments with custom QPainter rendering.

This module provides flight instrument widgets including ArtificialHorizon and
ClimbIndicator with exact visual reproduction from the original application.

Extracted from the original ulgen_ui_test.py ArtificialHorizon and ClimbIndicator
classes to maintain 100% visual and functional compatibility.
"""

import math
import random
from typing import Optional
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QPen, QBrush, QRadialGradient, QColor, QFont
from PySide6.QtCore import Qt, QTimer, QPoint, QRect, Signal

from ...models.telemetry import TelemetryData, TelemetryService


class ArtificialHorizon(QWidget):
    """Artificial horizon flight instrument with real-time attitude display.
    
    This class is a direct port of the original ArtificialHorizon from ulgen_ui_test.py,
    maintaining exact visual appearance including:
    - Sky/ground gradient backgrounds
    - Horizon line with roll/pitch indication
    - Aircraft symbol in center
    - Smooth animation updates
    """
    
    # Signals
    attitude_updated = Signal(float, float)  # roll, pitch
    
    def __init__(self, parent: Optional[QWidget] = None, 
                 telemetry_service: Optional[TelemetryService] = None) -> None:
        """Initialize artificial horizon instrument.
        
        Args:
            parent: Parent widget
            telemetry_service: Telemetry service for data updates (optional)
        """
        super().__init__(parent)
        
        # Set minimum size - matches original
        self.setMinimumSize(200, 200)
        
        # Flight attitude values - matches original initialization
        self.roll = 0.0
        self.pitch = 0.0
        
        # Telemetry integration
        self.telemetry_service = telemetry_service
        if self.telemetry_service:
            self.telemetry_service.data_updated.connect(self._on_telemetry_update)
        else:
            # Fallback to original timer-based updates if no telemetry service
            self._setup_mock_timer()
    
    def _setup_mock_timer(self) -> None:
        """Setup mock timer updates - matches original timer logic."""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_mock_values)
        self.timer.start(100)  # 100ms matches original
    
    def _update_mock_values(self) -> None:
        """Update with mock values - exact match to original update_values method."""
        # Matches original logic exactly:
        # self.roll += random.uniform(-1, 1)
        # self.pitch += random.uniform(-0.5, 0.5)
        self.roll += random.uniform(-1, 1)
        self.pitch += random.uniform(-0.5, 0.5)
        
        # Apply original limits
        self.roll = max(min(self.roll, 30), -30)    # -30 to 30 degrees
        self.pitch = max(min(self.pitch, 15), -15)  # -15 to 15 degrees
        
        # Trigger repaint
        self.update()
        
        # Emit signal for external listeners
        self.attitude_updated.emit(self.roll, self.pitch)
    
    def _on_telemetry_update(self, data: TelemetryData) -> None:
        """Handle telemetry data updates.
        
        Args:
            data: Updated telemetry data
        """
        self.roll = data.roll
        self.pitch = data.pitch
        self.update()
        self.attitude_updated.emit(self.roll, self.pitch)
    
    def update_attitude(self, roll: float, pitch: float) -> None:
        """Update attitude values and trigger repaint.
        
        Args:
            roll: Roll angle in degrees  
            pitch: Pitch angle in degrees
        """
        self.roll = roll
        self.pitch = pitch
        self.update()  # Trigger repaint
    
    def update_data(self, data) -> None:
        """Update with telemetry data.
        
        Args:
            data: TelemetryData object with attitude information
        """
        self.update_attitude(data.roll, data.pitch)
    
    def paintEvent(self, event) -> None:
        """Custom paint event - exact reproduction of original paintEvent."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        center_x = width / 2
        center_y = height / 2
        radius = min(width, height) / 2 - 10
        
        # Sky and ground background with roll rotation - matches original exactly
        painter.save()
        painter.translate(center_x, center_y)
        painter.rotate(-self.roll)  # Negative roll for correct rotation
        
        # Sky (blue gradient) - matches original colors and positioning
        sky_rect = QRect(-radius, -radius - self.pitch * 5, radius * 2, radius * 2)
        sky_gradient = QRadialGradient(0, 0, radius * 2)
        sky_gradient.setColorAt(0, QColor(135, 206, 250))  # Light blue (original)
        sky_gradient.setColorAt(1, QColor(0, 0, 139))      # Dark blue (original)
        painter.setBrush(QBrush(sky_gradient))
        painter.setPen(Qt.NoPen)
        painter.drawRect(sky_rect)
        
        # Ground (brown gradient) - matches original colors and positioning  
        ground_rect = QRect(-radius, 0 - self.pitch * 5, radius * 2, radius * 2)
        ground_gradient = QRadialGradient(0, 0, radius * 2)
        ground_gradient.setColorAt(0, QColor(139, 69, 19))   # Light brown (original)
        ground_gradient.setColorAt(1, QColor(101, 67, 33))   # Dark brown (original)
        painter.setBrush(QBrush(ground_gradient))
        painter.setPen(Qt.NoPen)
        painter.drawRect(ground_rect)
        
        # Horizon line - matches original styling and positioning
        painter.setPen(QPen(Qt.white, 2))  # White, 2px width (original)
        painter.drawLine(-radius, -self.pitch * 5, radius, -self.pitch * 5)
        
        painter.restore()
        
        # Outer frame circle - matches original styling
        painter.setPen(QPen(Qt.gray, 2))   # Gray, 2px width (original)
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(QPoint(center_x, center_y), radius, radius)
        
        # Center aircraft symbol - matches original exactly
        painter.setPen(QPen(Qt.yellow, 2))  # Yellow, 2px width (original)
        
        # Horizontal line (wings)
        painter.drawLine(center_x - 20, center_y, center_x + 20, center_y)
        
        # Vertical line (fuselage)
        painter.drawLine(center_x, center_y - 5, center_x, center_y + 5)
        
        # Bottom line (tail indicator)
        painter.drawLine(center_x - 5, center_y + 10, center_x + 5, center_y + 10)


class ClimbIndicator(QWidget):
    """Climb rate indicator with animated needle display.
    
    This class is a direct port of the original ClimbIndicator from ulgen_ui_test.py,
    maintaining exact visual appearance including:
    - Circular gauge with scale markings
    - Animated needle showing climb rate
    - Scale labels and text
    - Real-time updates
    """
    
    # Signals  
    climb_rate_updated = Signal(float)  # climb_rate
    
    def __init__(self, parent: Optional[QWidget] = None,
                 telemetry_service: Optional[TelemetryService] = None) -> None:
        """Initialize climb rate indicator.
        
        Args:
            parent: Parent widget
            telemetry_service: Telemetry service for data updates (optional)
        """
        super().__init__(parent)
        
        # Set minimum size - matches original
        self.setMinimumSize(120, 200)
        
        # Climb rate value - matches original initialization
        self.climb_rate = 0.0  # ft/min
        
        # Telemetry integration
        self.telemetry_service = telemetry_service
        if self.telemetry_service:
            self.telemetry_service.data_updated.connect(self._on_telemetry_update)
        else:
            # Fallback to original timer-based updates if no telemetry service
            self._setup_mock_timer()
    
    def _setup_mock_timer(self) -> None:
        """Setup mock timer updates - matches original timer logic."""
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_mock_values)
        self.timer.start(200)  # 200ms matches original
    
    def _update_mock_values(self) -> None:
        """Update with mock values - exact match to original update_values method."""
        # Matches original logic exactly:
        # self.climb_rate = random.uniform(-800, 800)
        self.climb_rate = random.uniform(-800, 800)  # -800 to 800 ft/min
        self.update()
        self.climb_rate_updated.emit(self.climb_rate)
    
    def _on_telemetry_update(self, data: TelemetryData) -> None:
        """Handle telemetry data updates.
        
        Args:
            data: Updated telemetry data
        """
        self.climb_rate = data.climb_rate
        self.update()
        self.climb_rate_updated.emit(self.climb_rate)
    
    def update_climb_rate(self, rate: float) -> None:
        """Update climb rate value manually.
        
        Args:
            rate: Climb rate in ft/min (-800 to +800)
        """
        self.climb_rate = max(min(rate, 800), -800)
        self.update()
    
    def update_data(self, data) -> None:
        """Update with telemetry data.
        
        Args:
            data: TelemetryData object with climb rate information
        """
        self.update_climb_rate(data.climb_rate)
        self.climb_rate_updated.emit(self.climb_rate)
    
    def paintEvent(self, event) -> None:
        """Custom paint event - exact reproduction of original paintEvent."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        center_x = width / 2
        center_y = height / 2
        radius = min(width, height) / 2 - 10
        
        # Black circular background - matches original
        painter.setBrush(QBrush(Qt.black))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPoint(center_x, center_y), radius, radius)
        
        # Scale markings and numbers - matches original exactly
        painter.setPen(QPen(Qt.white, 1))  # White, 1px width (original)
        painter.setFont(QFont("Arial", 8))  # Arial, 8pt (original)
        
        # Draw scale lines and numbers - matches original loop logic
        for i in range(9):  # 0-8 range matches original
            angle = (i - 4) * 30  # -120 to +120 degrees in 30° steps
            
            # Calculate line positions - matches original math
            x1 = center_x + radius * 0.8 * math.sin(math.radians(angle))
            y1 = center_y - radius * 0.8 * math.cos(math.radians(angle))
            x2 = center_x + radius * 0.9 * math.sin(math.radians(angle))
            y2 = center_y - radius * 0.9 * math.cos(math.radians(angle))
            
            # Draw scale line
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))
            
            # Scale numbers - matches original calculation and positioning
            value = (i - 4) * 2  # Scale: -8, -6, -4, -2, 0, 2, 4, 6, 8
            text = str(value)
            text_width = painter.fontMetrics().horizontalAdvance(text)
            text_x = center_x + radius * 0.7 * math.sin(math.radians(angle)) - text_width / 2
            text_y = center_y - radius * 0.7 * math.cos(math.radians(angle)) + 4
            painter.drawText(int(text_x), int(text_y), text)
        
        # Center text labels - matches original exactly
        painter.setFont(QFont("Arial", 8, QFont.Bold))  # Bold font for labels
        painter.drawText(center_x - 20, center_y - radius * 0.3, "CLIMB")
        painter.drawText(center_x - 30, center_y - radius * 0.15, "1000 FT PER MINUTE")
        
        # Needle (pointer) - matches original calculation and styling
        painter.save()
        
        # Calculate needle angle - matches original: 1000 ft/min = 60 degrees
        angle = self.climb_rate / 1000.0 * 120  # Scale factor matches original
        angle = max(min(angle, 120), -120)      # Limit to ±120 degrees (original)
        
        painter.translate(center_x, center_y)
        painter.rotate(-angle)  # Negative for correct direction
        
        # Draw needle - matches original styling
        painter.setPen(QPen(Qt.white, 2))  # White, 2px width (original)
        painter.drawLine(0, 0, 0, -radius * 0.8)  # Length matches original
        
        painter.restore()
        
        # Outer frame circle - matches original styling
        painter.setPen(QPen(Qt.gray, 2))   # Gray, 2px width (original)
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(QPoint(center_x, center_y), radius, radius)