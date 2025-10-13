"""Drone telemetry page for the ULGEN GUI application.

This module contains the drone page with flight instruments, telemetry displays,
video feed, and control buttons exactly as in the original application.

Extracted from create_drone_telemetry_page() method to maintain 100% compatibility.
"""

from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QLCDNumber, QProgressBar, QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from ulgen.core.theme import ThemeManager, ColorScheme
from ulgen.utils.platform import PlatformDetector
from ulgen.models.telemetry import TelemetryService, TelemetryData
from ulgen.ui.components.cards import ResponsiveCard
from ulgen.ui.widgets.video_feed import VideoFeedWidget
from ulgen.ui.widgets.instruments import ArtificialHorizon, ClimbIndicator


class DronePage(QWidget):
    """Drone telemetry page with flight instruments and controls.
    
    This class recreates the exact drone telemetry page from the original application,
    including:
    - Flight data displays (altitude, speed, battery, signal)
    - Video feed with drone camera
    - Flight instruments (artificial horizon, climb indicator)
    - Control buttons (takeoff, landing, back to main)
    """
    
    # Signals
    back_to_main_requested = Signal()
    takeoff_requested = Signal()
    landing_requested = Signal()
    
    def __init__(self, theme_manager: ThemeManager, platform_detector: PlatformDetector, 
                 telemetry_service: TelemetryService, parent: Optional[QWidget] = None) -> None:
        """Initialize drone page.
        
        Args:
            theme_manager: Theme manager instance
            platform_detector: Platform detector instance
            telemetry_service: Telemetry service for live data
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.platform_detector = platform_detector
        self.telemetry_service = telemetry_service
        
        # Setup page UI
        self._setup_ui()
        
        # Connect theme changes
        if self.theme_manager:
            self.theme_manager.theme_changed.connect(self._on_theme_changed)
            
        # Connect telemetry updates
        if self.telemetry_service:
            self.telemetry_service.data_updated.connect(self._update_telemetry_displays)
    
    def _setup_ui(self) -> None:
        """Setup the drone page user interface."""
        colors = self.theme_manager.get_current_colors()
        self.setStyleSheet(f"background-color: {colors.bg_color};")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Create header
        header = self._create_header()
        layout.addLayout(header)
        layout.addSpacing(20)
        
        # Create telemetry grid
        telemetry_grid = self._create_telemetry_grid()
        layout.addLayout(telemetry_grid, 1)
        
        # Create control buttons
        control_layout = self._create_control_buttons()
        layout.addSpacing(15)
        layout.addLayout(control_layout)
    
    def _create_header(self) -> QHBoxLayout:
        """Create the page header with title and status."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        
        header = QHBoxLayout()
        
        title = QLabel("ÜLGEN DRONE TELEMETRY")
        title.setFont(QFont(font_family, 22, QFont.Bold))
        title.setStyleSheet(f"color: {colors.primary_color}; border: none;")
        
        header.addWidget(title)
        header.addStretch()
        
        # Status indicator
        status_label = QLabel("🟢 Online - Aktif Uçuş")
        status_label.setFont(QFont(font_family, 14))
        status_label.setStyleSheet(f"color: {colors.success_color}; border: none;")
        
        header.addWidget(status_label)
        
        return header
    
    def _create_telemetry_grid(self) -> QGridLayout:
        """Create the main telemetry grid layout."""
        telemetry_grid = QGridLayout()
        telemetry_grid.setSpacing(20)
        
        # Left top: Flight data card
        flight_data_card = self._create_flight_data_card()
        telemetry_grid.addWidget(flight_data_card, 0, 0, 1, 3)
        
        # Left bottom: Video feed card
        video_card = self._create_video_card()
        telemetry_grid.addWidget(video_card, 1, 0, 1, 3)
        
        # Right: Instruments card (spans both rows)
        instruments_card = self._create_instruments_card()
        telemetry_grid.addWidget(instruments_card, 0, 3, 2, 3)
        
        return telemetry_grid
    
    def _create_flight_data_card(self) -> ResponsiveCard:
        """Create the flight data card with LCD displays and progress bars."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()
        
        flight_data_card = ResponsiveCard()
        flight_data_card.setStyleSheet(f"""
            ResponsiveCard {{
                background: {colors.card_color};
                border-radius: {border_radius};
                border: none;
            }}
        """)
        
        flight_layout = QVBoxLayout()
        
        flight_title = QLabel("Uçuş Verileri")
        flight_title.setFont(QFont(font_family, 16, QFont.Bold))
        flight_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        # LCD displays for altitude and speed
        data_grid = QGridLayout()
        data_grid.setSpacing(15)
        
        # Altitude LCD
        altitude_label = QLabel("Yükseklik (m)")
        altitude_label.setFont(QFont(font_family, 12))
        altitude_label.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        self.altitude_lcd = QLCDNumber()
        self.altitude_lcd.setDigitCount(5)
        self.altitude_lcd.setSegmentStyle(QLCDNumber.Flat)
        self.altitude_lcd.setStyleSheet(f"""
            QLCDNumber {{
                background: {colors.bg_color};
                color: {colors.primary_color};
                border: none;
            }}
        """)
        self.altitude_lcd.setMinimumHeight(60)
        self.altitude_lcd.display("123.4")
        
        # Speed LCD
        speed_label = QLabel("Hız (km/s)")
        speed_label.setFont(QFont(font_family, 12))
        speed_label.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        self.speed_lcd = QLCDNumber()
        self.speed_lcd.setDigitCount(5)
        self.speed_lcd.setSegmentStyle(QLCDNumber.Flat)
        self.speed_lcd.setStyleSheet(f"""
            QLCDNumber {{
                background: {colors.bg_color};
                color: {colors.info_color};
                border: none;
            }}
        """)
        self.speed_lcd.setMinimumHeight(60)
        self.speed_lcd.display("45.6")
        
        data_grid.addWidget(altitude_label, 0, 0)
        data_grid.addWidget(self.altitude_lcd, 1, 0)
        data_grid.addWidget(speed_label, 0, 1)
        data_grid.addWidget(self.speed_lcd, 1, 1)
        
        # Progress bars for battery and signal
        status_grid = QGridLayout()
        status_grid.setSpacing(15)
        
        # Battery progress bar
        battery_label = QLabel("Batarya")
        battery_label.setFont(QFont(font_family, 12))
        battery_label.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        self.battery_progress = QProgressBar()
        self.battery_progress.setRange(0, 100)
        self.battery_progress.setValue(80)
        self.battery_progress.setTextVisible(True)
        self.battery_progress.setFormat("%p%")
        self.battery_progress.setStyleSheet(f"""
            QProgressBar {{
                background: {colors.bg_color};
                border: none;
                border-radius: 5px;
                text-align: center;
                height: 20px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #43a047, stop:1 #66bb6a);
                border-radius: 5px;
            }}
        """)
        
        # Signal progress bar
        signal_label = QLabel("Sinyal Gücü")
        signal_label.setFont(QFont(font_family, 12))
        signal_label.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        self.signal_progress = QProgressBar()
        self.signal_progress.setRange(0, 100)
        self.signal_progress.setValue(90)
        self.signal_progress.setTextVisible(True)
        self.signal_progress.setFormat("%p%")
        self.signal_progress.setStyleSheet(f"""
            QProgressBar {{
                background: {colors.bg_color};
                border: none;
                border-radius: 5px;
                text-align: center;
                height: 20px;
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1976d2, stop:1 #42a5f5);
                border-radius: 5px;
            }}
        """)
        
        status_grid.addWidget(battery_label, 0, 0)
        status_grid.addWidget(self.battery_progress, 1, 0)
        status_grid.addWidget(signal_label, 0, 1)
        status_grid.addWidget(self.signal_progress, 1, 1)
        
        flight_layout.addWidget(flight_title)
        flight_layout.addSpacing(10)
        flight_layout.addLayout(data_grid)
        flight_layout.addSpacing(20)
        flight_layout.addLayout(status_grid)
        flight_layout.addStretch()
        
        flight_data_card.add_layout(flight_layout)
        return flight_data_card
    
    def _create_video_card(self) -> ResponsiveCard:
        """Create the drone video feed card."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()
        
        video_card = ResponsiveCard()
        video_card.setStyleSheet(f"""
            ResponsiveCard {{
                background: {colors.card_color};
                border-radius: {border_radius};
                border: none;
            }}
        """)
        
        video_layout = QVBoxLayout()
        
        video_title = QLabel("Drone Kamera")
        video_title.setFont(QFont(font_family, 16, QFont.Bold))
        video_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        # Drone video widget (set to drone camera by default)
        self.drone_video = VideoFeedWidget(bg_color=colors.card_color)
        self.drone_video.camera_selector.setCurrentIndex(1)  # Select drone camera
        
        video_layout.addWidget(video_title)
        video_layout.addWidget(self.drone_video, 1)
        
        video_card.add_layout(video_layout)
        return video_card
    
    def _create_instruments_card(self) -> ResponsiveCard:
        """Create the flight instruments card."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()
        
        instruments_card = ResponsiveCard()
        instruments_card.setStyleSheet(f"""
            ResponsiveCard {{
                background: {colors.card_color};
                border-radius: {border_radius};
                border: none;
            }}
        """)
        
        instruments_layout = QVBoxLayout()
        
        instruments_title = QLabel("Uçuş Enstrümanları")
        instruments_title.setFont(QFont(font_family, 16, QFont.Bold))
        instruments_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        # Flight instruments layout
        gauges_layout = QHBoxLayout()
        
        # Artificial horizon
        self.artificial_horizon = ArtificialHorizon()
        
        # Climb indicator
        self.climb_indicator = ClimbIndicator()
        
        # Add with 3:1 ratio (horizon is wider)
        gauges_layout.addWidget(self.artificial_horizon, 3)
        gauges_layout.addWidget(self.climb_indicator, 1)
        
        instruments_layout.addWidget(instruments_title)
        instruments_layout.addSpacing(10)
        instruments_layout.addLayout(gauges_layout, 1)
        
        instruments_card.add_layout(instruments_layout)
        return instruments_card
    
    def _create_control_buttons(self) -> QHBoxLayout:
        """Create the control button layout."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()
        
        control_layout = QHBoxLayout()
        
        # Back button
        back_btn = QPushButton("◀ Ana Sayfaya Dön")
        back_btn.setFont(QFont(font_family, 12, QFont.Bold))
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.setStyleSheet(f"""
            QPushButton {{
                background: {colors.bg_color};
                color: {colors.text_color};
                border: 1px solid {colors.card_border};
                border-radius: {border_radius};
                padding: 10px 20px;
            }}
            QPushButton:hover {{
                background: {colors.card_border};
            }}
        """)
        back_btn.clicked.connect(self.back_to_main_requested.emit)
        
        # Takeoff button
        takeoff_btn = QPushButton("▲ Kalkış")
        takeoff_btn.setFont(QFont(font_family, 12, QFont.Bold))
        takeoff_btn.setCursor(Qt.PointingHandCursor)
        takeoff_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #66bb6a, stop:1 #43a047);
                color: white;
                border: none;
                border-radius: {border_radius};
                padding: 10px 20px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #43a047, stop:1 #2e7d32);
            }}
        """)
        takeoff_btn.clicked.connect(self.takeoff_requested.emit)
        
        # Landing button
        land_btn = QPushButton("▼ İniş")
        land_btn.setFont(QFont(font_family, 12, QFont.Bold))
        land_btn.setCursor(Qt.PointingHandCursor)
        land_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef5350, stop:1 #e53935);
                color: white;
                border: none;
                border-radius: {border_radius};
                padding: 10px 20px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #e53935, stop:1 #c62828);
            }}
        """)
        land_btn.clicked.connect(self.landing_requested.emit)
        
        control_layout.addWidget(back_btn)
        control_layout.addStretch()
        control_layout.addWidget(takeoff_btn)
        control_layout.addWidget(land_btn)
        
        return control_layout
    
    def _update_telemetry_displays(self, data: TelemetryData) -> None:
        """Update telemetry displays with new data.
        
        Args:
            data: Updated telemetry data
        """
        if hasattr(self, 'altitude_lcd'):
            self.altitude_lcd.display(f"{data.altitude:.1f}")
            
        if hasattr(self, 'speed_lcd'):
            self.speed_lcd.display(f"{data.speed:.1f}")
            
        if hasattr(self, 'battery_progress'):
            self.battery_progress.setValue(data.battery_level)
            
        if hasattr(self, 'signal_progress'):
            self.signal_progress.setValue(data.signal_strength)
    
    def _on_theme_changed(self, colors: ColorScheme) -> None:
        """Handle theme change events."""
        self._apply_theme()
    
    def _apply_theme(self) -> None:
        """Apply current theme to the page."""
        colors = self.theme_manager.get_current_colors()
        self.setStyleSheet(f"background-color: {colors.bg_color};")
        
        # Update video widget theme
        if hasattr(self, 'drone_video'):
            self.drone_video.set_bg_color(colors.card_color)