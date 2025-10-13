"""Video feed system with OpenCV integration.

This module provides video capture and display functionality with camera selection,
matching the exact implementation from the original VideoFeedWidget class.

Extracted from the original ulgen_ui_test.py VideoFeedWidget to maintain 100%
functional compatibility with camera switching and OpenCV integration.
"""

import cv2
from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSizePolicy
)
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtCore import Qt, QTimer, Signal

from ...core.theme import ColorScheme


class VideoFeedWidget(QWidget):
    """OpenCV-based video feed widget with camera selection.
    
    This class is a direct port of the original VideoFeedWidget from ulgen_ui_test.py,
    maintaining exact functionality including:
    - Camera source selection (Vehicle Camera/Drone Camera)  
    - OpenCV video capture and display
    - Frame update timer (30ms intervals)
    - Theme-aware styling
    - Proper resource cleanup
    """
    
    # Signals
    camera_changed = Signal(int)  # camera_id
    frame_updated = Signal()      # emitted on each frame update
    
    def __init__(self, parent: Optional[QWidget] = None, bg_color: str = "#FFFFFF") -> None:
        """Initialize video feed widget.
        
        Args:
            parent: Parent widget
            bg_color: Background color for video display area
        """
        super().__init__(parent)
        self.bg_color = bg_color
        self.camera_source = 0  # Default camera (matches original)
        
        # Initialize UI components
        self._setup_ui()
        
        # OpenCV video capture - matches original initialization
        self.cap = cv2.VideoCapture()
        if not self.cap.isOpened():
            self.label.setText("Unable to open camera.")
            
        # Frame update timer - matches original 30ms interval
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_frame)
        self.timer.start(30)  # 30ms = ~33 FPS (matches original)
    
    def _setup_ui(self) -> None:
        """Set up the user interface components."""
        # Main layout with no margins (matches original)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        # Camera selection toolbar (matches original exactly)
        self._create_camera_toolbar()
        
        # Video display label (matches original configuration)
        self._create_video_display()
    
    def _create_camera_toolbar(self) -> None:
        """Create camera selection toolbar - exact match to original."""
        self.toolbar = QHBoxLayout()
        
        # Camera selector combobox with exact original items and styling
        self.camera_selector = QComboBox()
        self.camera_selector.addItem("Araç Kamerası", 0)     # Vehicle Camera (Turkish)
        self.camera_selector.addItem("Dron Kamerası", 1)     # Drone Camera (Turkish)
        
        # Apply styling (will be updated by theme system)
        self._update_camera_selector_style()
        
        # Connect signal - matches original
        self.camera_selector.currentIndexChanged.connect(self.change_camera)
        
        # Toolbar layout - matches original
        camera_label = QLabel("Kamera:")  # Turkish label matches original
        self.toolbar.addWidget(camera_label)
        self.toolbar.addWidget(self.camera_selector)
        self.toolbar.addStretch()
        
        # Add toolbar to main layout
        self.layout.addLayout(self.toolbar)
    
    def _create_video_display(self) -> None:
        """Create video display area - exact match to original."""
        self.label = QLabel()
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setMinimumSize(320, 180)  # Matches original minimum size
        self.label.setStyleSheet(f"background-color: {self.bg_color};")
        self.label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Add to main layout
        self.layout.addWidget(self.label)
    
    def change_camera(self, index: int) -> None:
        """Change camera source - exact match to original method.
        
        Args:
            index: ComboBox index (not used, we use currentData())
        """
        camera_id = self.camera_selector.currentData()
        
        # Release current capture if open
        if self.cap.isOpened():
            self.cap.release()
            
        # Open new camera source  
        self.cap = cv2.VideoCapture(camera_id)
        if not self.cap.isOpened():
            self.label.setText(f"Unable to open camera source: {camera_id}")
        
        # Emit signal for external listeners
        self.camera_changed.emit(camera_id)
    
    def _update_frame(self) -> None:
        """Update video frame - exact match to original update_frame method."""
        ret, frame = self.cap.read()
        if ret:
            # Convert BGR to RGB (OpenCV uses BGR, Qt uses RGB)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame.shape
            
            # Create QImage from frame data
            image = QImage(frame, w, h, w * ch, QImage.Format_RGB888)
            
            # Scale pixmap to fit label while maintaining aspect ratio
            pixmap = QPixmap.fromImage(image).scaled(
                self.label.width(), 
                self.label.height(),
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation  # Matches original
            )
                
            self.label.setPixmap(pixmap)
            
            # Emit frame updated signal
            self.frame_updated.emit()
    
    def apply_theme(self, colors: ColorScheme) -> None:
        """Apply theme colors to video widget.
        
        Args:
            colors: Color scheme to apply
        """
        # Update background color
        self.bg_color = colors.card_color
        self.label.setStyleSheet(f"background-color: {self.bg_color};")
        
        # Update camera selector styling
        self._update_camera_selector_style()
    
    def _update_camera_selector_style(self) -> None:
        """Update camera selector styling with current background color."""
        self.camera_selector.setStyleSheet(f"""
            QComboBox {{
                background: {self.bg_color};
                color: #333;
                padding: 4px;
                border-radius: 4px;
                border: 1px solid #ccc;
            }}
        """)
    
    def set_bg_color(self, color: str) -> None:
        """Set background color - matches original method.
        
        Args:
            color: Background color hex string
        """
        self.bg_color = color
        self.label.setStyleSheet(f"background-color: {self.bg_color};")
        self._update_camera_selector_style()
    
    def closeEvent(self, event) -> None:
        """Handle widget close event - cleanup resources.
        
        Args:
            event: Close event
        """
        self.cleanup_resources()
        event.accept()
    
    def cleanup_resources(self) -> None:
        """Clean up OpenCV and timer resources."""
        try:
            # Stop timer
            if hasattr(self, 'timer') and self.timer and not self.timer.parent() is None:
                self.timer.stop()
            
            # Release OpenCV capture
            if hasattr(self, 'cap') and self.cap:
                try:
                    if hasattr(self.cap, 'isOpened') and self.cap.isOpened():
                        self.cap.release()
                except Exception:
                    pass  # Ignore cleanup errors
        except RuntimeError:
            pass  # Qt objects may already be deleted
    
    def __del__(self) -> None:
        """Destructor - ensure resources are cleaned up."""
        try:
            self.cleanup_resources()
        except Exception:
            pass  # Ignore all destructor errors