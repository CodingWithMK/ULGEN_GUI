"""Main dashboard page for the ULGEN GUI application.

This module contains the main page with the complete dashboard layout including
video feed, analysis cards, data displays, and all UI components from the original.

Extracted from create_main_page() method to maintain 100% visual and functional compatibility.
"""

from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton, 
    QFrame, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QPixmap

from ulgen.core.theme import ThemeManager, ColorScheme
from ulgen.utils.platform import PlatformDetector
from ulgen.ui.components.cards import ResponsiveCard
from ulgen.ui.widgets.video_feed import VideoFeedWidget


class MainPage(QWidget):
    """Main dashboard page with complete UI layout.
    
    This class recreates the exact main page layout from the original application,
    including:
    - Topbar with platform info and status indicators
    - 14-column responsive grid layout
    - Video feed card (2 rows, 6 columns)
    - Data analysis card (1 row, 4 columns) 
    - Datasets card (1 row, 4 columns)
    - Analysis tools card (2 rows, 4 columns)
    - Issue notification bar
    """
    
    # Signals
    analyze_requested = Signal()
    upload_requested = Signal()
    settings_requested = Signal()
    
    def __init__(self, theme_manager: ThemeManager, platform_detector: PlatformDetector, parent: Optional[QWidget] = None) -> None:
        """Initialize main page.
        
        Args:
            theme_manager: Theme manager instance
            platform_detector: Platform detector instance
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.platform_detector = platform_detector
        
        # Setup page UI
        self._setup_ui()
        
        # Connect theme changes
        if self.theme_manager:
            self.theme_manager.theme_changed.connect(self._on_theme_changed)
    
    def _setup_ui(self) -> None:
        """Setup the main page user interface."""
        colors = self.theme_manager.get_current_colors()
        self.setStyleSheet(f"background-color: {colors.bg_color};")
        
        # Create main layout with scroll area for responsiveness
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        
        # Create content widget
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(24, 24, 24, 24)
        
        # Create topbar
        topbar = self._create_topbar()
        content_layout.addLayout(topbar)
        
        # Create main content grid
        grid = self._create_main_grid()
        content_layout.addLayout(grid, 1)  # stretch factor 1
        
        # Create issue notification bar
        issue_bar = self._create_issue_bar()
        content_layout.addWidget(issue_bar)
        
        # Setup scroll area
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
    
    def _create_topbar(self) -> QHBoxLayout:
        """Create the top information bar."""
        colors = self.theme_manager.get_current_colors()
        platform_info = self.platform_detector.get_platform_info()
        font_family = self.platform_detector.get_font_family()
        
        top_bar = QHBoxLayout()
        top_bar.setContentsMargins(0, 0, 0, 24)
        
        # Left: Logo and system info
        logo_container = QHBoxLayout()
        
        cast_icon = QLabel("📡")
        cast_icon.setFont(QFont(font_family, 18))
        cast_icon.setStyleSheet(f"color: {colors.gray_color}; border: none;")
        
        title_container = QVBoxLayout()
        title_container.setSpacing(2)
        
        logo_label = QLabel("<b>ÜLGEN</b>")
        logo_label.setFont(QFont(font_family, 22, QFont.Bold))
        logo_label.setStyleSheet(f"color: {colors.primary_color}; border: none;")
        
        system_label = QLabel(f"Raspberry Pi 5 • {platform_info[0]}")
        system_label.setFont(QFont(font_family, 10))
        system_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
        
        title_container.addWidget(logo_label)
        title_container.addWidget(system_label)
        
        logo_container.addWidget(cast_icon)
        logo_container.addSpacing(10)
        logo_container.addLayout(title_container)
        
        top_bar.addLayout(logo_container)
        top_bar.addStretch()
        
        # Center: Status indicators
        nav_container = self._create_status_indicators()
        top_bar.addLayout(nav_container)
        top_bar.addStretch()
        
        return top_bar
    
    def _create_status_indicators(self) -> QHBoxLayout:
        """Create the center status indicator boxes."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()
        
        nav_container = QHBoxLayout()
        nav_container.setSpacing(16)
        nav_container.setAlignment(Qt.AlignCenter)
        
        def create_info_box(icon: str, value: str, label: str, color: str) -> QFrame:
            frame = QFrame()
            frame.setStyleSheet(f"""
                QFrame {{
                    background: {colors.card_color};
                    border-radius: {border_radius};
                    border: none;
                }}
            """)
            
            layout = QVBoxLayout(frame)
            layout.setContentsMargins(10, 8, 10, 8)
            layout.setSpacing(2)
            
            icon_label = QLabel(icon)
            icon_label.setFont(QFont(font_family, 18))
            icon_label.setAlignment(Qt.AlignCenter)
            icon_label.setStyleSheet("border: none;")
            
            value_label = QLabel(value)
            value_label.setFont(QFont(font_family, 14, QFont.Bold))
            value_label.setStyleSheet(f"color: {color}; border: none;")
            value_label.setAlignment(Qt.AlignCenter)
            
            desc_label = QLabel(label)
            desc_label.setFont(QFont(font_family, 10))
            desc_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
            desc_label.setAlignment(Qt.AlignCenter)
            
            layout.addWidget(icon_label)
            layout.addWidget(value_label)
            layout.addWidget(desc_label)
            
            return frame
        
        # Create info boxes with theme-aware colors
        temp_box = create_info_box("🌡️", "13%", "Temp", colors.primary_color)
        battery_box = create_info_box("🔋", "73%", "Battery", colors.success_color)
        bearings_box = create_info_box("🔄", "45", "Bearings", colors.danger_color)
        torque_box = create_info_box("🛞", "2500", "Torque", colors.accent_color)
        watt_box = create_info_box("⚡", "10W", "Watt", colors.info_color)
        
        nav_container.addWidget(temp_box)
        nav_container.addWidget(battery_box)
        nav_container.addWidget(bearings_box)
        nav_container.addWidget(torque_box)
        nav_container.addWidget(watt_box)
        
        return nav_container
    
    def _create_main_grid(self) -> QGridLayout:
        """Create the main 14-column responsive grid layout."""
        colors = self.theme_manager.get_current_colors()
        border_radius = self.platform_detector.get_border_radius()
        
        grid = QGridLayout()
        grid.setSpacing(20)
        
        # LEFT: Video card (2 rows, 6 columns)
        self.video_card = self._create_video_card()
        grid.addWidget(self.video_card, 0, 0, 2, 6)
        
        # RIGHT TOP: Data card (1 row, 4 columns)
        self.data_card = self._create_data_card()
        grid.addWidget(self.data_card, 0, 6, 1, 4)
        
        # RIGHT BOTTOM: Datasets card (1 row, 4 columns)  
        self.datasets_card = self._create_datasets_card()
        grid.addWidget(self.datasets_card, 1, 6, 1, 4)
        
        # FAR RIGHT: Analysis card (2 rows, 4 columns)
        self.analysis_card = self._create_analysis_card()
        grid.addWidget(self.analysis_card, 0, 10, 2, 4)
        
        # Set column stretch factors for responsive behavior
        for col in range(14):
            grid.setColumnStretch(col, 1)
        
        return grid
    
    def _create_video_card(self) -> ResponsiveCard:
        """Create the video feed card."""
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
        
        video_title = QLabel("Live Video Feed")
        video_title.setFont(QFont(font_family, 14, QFont.Bold))
        video_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        # Video widget with correct theme colors
        self.video_widget = VideoFeedWidget(bg_color=colors.card_color)
        
        # Status bar
        status_container = QFrame()
        status_container.setStyleSheet(f"""
            QFrame {{
                background: {colors.card_color};
                border: none;
            }}
        """)
        status_layout = QHBoxLayout(status_container)
        status_layout.setContentsMargins(0, 8, 0, 0)
        
        status_icon = QLabel("🟢")
        status_text = QLabel("System idle - Waiting for processing command")
        status_text.setFont(QFont(font_family, 11))
        status_text.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
        
        status_layout.addWidget(status_icon)
        status_layout.addWidget(status_text, 1)
        
        video_layout.addWidget(video_title)
        video_layout.addWidget(self.video_widget, 1)
        video_layout.addWidget(status_container)
        
        video_card.add_layout(video_layout, 1)
        return video_card
    
    def _create_data_card(self) -> ResponsiveCard:
        """Create the data analysis card."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()
        
        data_card = ResponsiveCard()
        data_card.setStyleSheet(f"""
            ResponsiveCard {{
                background: {colors.card_color};
                border-radius: {border_radius};
                border: none;
            }}
        """)
        
        data_layout = QVBoxLayout()
        
        data_title = QLabel("Image Analysis")
        data_title.setFont(QFont(font_family, 14, QFont.Bold))
        data_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        accuracy_container = QHBoxLayout()
        accuracy_label = QLabel("Accuracy Rate:")
        accuracy_label.setFont(QFont(font_family, 12))
        accuracy_label.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        accuracy_value = QLabel("10%")
        accuracy_value.setFont(QFont(font_family, 12, QFont.Bold))
        accuracy_value.setStyleSheet(f"color: {colors.accent_color}; border: none;")
        
        accuracy_container.addWidget(accuracy_label)
        accuracy_container.addWidget(accuracy_value)
        accuracy_container.addStretch()
        
        task_layout = QVBoxLayout()
        current_task = QLabel("Current Task: <b>none</b>")
        current_task.setFont(QFont(font_family, 11))
        current_task.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
        
        epochs_label = QLabel(f"Epochs Available: <span style='color:{colors.accent_color}'><b>false</b></span>")
        epochs_label.setFont(QFont(font_family, 11))
        epochs_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
        
        task_layout.addWidget(current_task)
        task_layout.addWidget(epochs_label)
        
        data_layout.addWidget(data_title)
        data_layout.addLayout(accuracy_container)
        data_layout.addSpacing(10)
        data_layout.addLayout(task_layout)
        data_layout.addStretch()
        
        data_card.add_layout(data_layout, 1)
        return data_card
    
    def _create_datasets_card(self) -> ResponsiveCard:
        """Create the datasets parameters card."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()
        
        datasets_card = ResponsiveCard()
        datasets_card.setStyleSheet(f"""
            ResponsiveCard {{
                background: {colors.card_color};
                border-radius: {border_radius};
                border: none;
            }}
        """)
        
        datasets_layout = QVBoxLayout()
        
        datasets_title = QLabel("DATASETS")
        datasets_title.setFont(QFont(font_family, 14, QFont.Bold))
        datasets_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        params_grid = QGridLayout()
        params_grid.setHorizontalSpacing(12)
        params_grid.setVerticalSpacing(8)
        
        # Dataset parameters
        params = [
            ("Mode", "Performance", "⚡"),
            ("Intake", "Neutral", "📥"),
            ("Frequency", "10.7Hz", "🔄")
        ]
        
        row = 0
        for label, value, icon in params:
            icon_label = QLabel(icon)
            icon_label.setFont(QFont(font_family, 16))
            icon_label.setStyleSheet("border: none;")
            
            name_label = QLabel(f"{label}:")
            name_label.setFont(QFont(font_family, 11))
            name_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")
            
            value_label = QLabel(f"<b>{value}</b>")
            value_label.setFont(QFont(font_family, 11))
            value_label.setStyleSheet(f"color: {colors.text_color}; border: none;")
            
            params_grid.addWidget(icon_label, row, 0)
            params_grid.addWidget(name_label, row, 1)
            params_grid.addWidget(value_label, row, 2)
            row += 1
        
        # Source box
        source_box = QFrame()
        source_box.setStyleSheet(f"""
            QFrame {{
                background: {colors.bg_color};
                border-radius: {border_radius};
                border: none;
                padding: 6px;
            }}
        """)
        
        source_layout = QHBoxLayout(source_box)
        source_icon = QLabel("🔗")
        source_icon.setFont(QFont(font_family, 16))
        source_icon.setStyleSheet("border: none;")
        
        source_text = QLabel("<b>SOURCES</b><br>ACTIVE")
        source_text.setFont(QFont(font_family, 11))
        source_text.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        source_layout.addWidget(source_icon)
        source_layout.addWidget(source_text)
        source_layout.addStretch()
        
        datasets_layout.addWidget(datasets_title)
        datasets_layout.addLayout(params_grid)
        datasets_layout.addSpacing(12)
        datasets_layout.addWidget(source_box)
        datasets_layout.addStretch()
        
        datasets_card.add_layout(datasets_layout, 1)
        return datasets_card
    
    def _create_analysis_card(self) -> ResponsiveCard:
        """Create the image analysis tools card."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()
        
        analyze_card = ResponsiveCard()
        analyze_card.setStyleSheet(f"""
            ResponsiveCard {{
                background: {colors.card_color};
                border-radius: {border_radius};
                border: none;
            }}
        """)
        
        analyze_layout = QVBoxLayout()
        
        analyze_title = QLabel("Image Analysis")
        analyze_title.setFont(QFont(font_family, 14, QFont.Bold))
        analyze_title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        
        # Preview area
        preview_img = QLabel()
        preview_img.setPixmap(QPixmap(320, 160))
        preview_img.setStyleSheet(f"""
            QLabel {{
                background: {colors.preview_bg}; 
                border-radius: {border_radius};
                border: none;
            }}
        """)
        preview_img.setMinimumHeight(160)
        preview_img.setAlignment(Qt.AlignCenter)
        preview_img.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Buttons
        eject_btn = self._create_gradient_button("⏏ Eject", border_radius)
        
        button_row = self._create_button_row(border_radius)
        
        analyze_btn = self._create_analyze_button(border_radius)
        
        analyze_layout.addWidget(analyze_title)
        analyze_layout.addWidget(preview_img, 1)
        analyze_layout.addWidget(eject_btn)
        analyze_layout.addLayout(button_row)
        analyze_layout.addWidget(analyze_btn)
        
        analyze_card.add_layout(analyze_layout, 1)
        return analyze_card
    
    def _create_gradient_button(self, text: str, border_radius: str) -> QPushButton:
        """Create a gradient button."""
        btn = QPushButton(text)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #d500f9, stop:1 #448aff);
                color: white; 
                border-radius: {border_radius}; 
                font-weight: bold;
                padding: 12px;
                font-size: 13px;
                border: none;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #448aff, stop:1 #d500f9);
            }}
        """)
        return btn
    
    def _create_button_row(self, border_radius: str) -> QHBoxLayout:
        """Create the button row with upload, CNN, and settings buttons."""
        colors = self.theme_manager.get_current_colors()
        
        button_row = QHBoxLayout()
        button_row.setSpacing(8)
        
        def create_button(text: str, icon: str, hover_gradient: str) -> QPushButton:
            btn = QPushButton(f"{icon} {text}")
            btn.setCursor(Qt.PointingHandCursor)
            
            bg_color = "#333333" if self.theme_manager.get_theme() == "dark" else "#ede7f6"
            text_color = "white" if self.theme_manager.get_theme() == "dark" else "#673ab7"
            
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {bg_color};
                    color: {text_color}; 
                    border-radius: {border_radius}; 
                    font-weight: bold;
                    padding: 8px 12px;
                    font-size: 13px;
                    border: none;
                }}
                QPushButton:hover {{
                    background: {hover_gradient};
                    color: white;
                }}
            """)
            return btn
        
        upload_btn = create_button(
            "Upload", "⏫", 
            "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7c4dff, stop:1 #536dfe)"
        )
        upload_btn.clicked.connect(self.upload_requested.emit)
        
        cnn_btn = create_button(
            "CNN", "🔎", 
            "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00897b, stop:1 #43a047)"
        )
        
        settings_btn = create_button(
            "", "⚙", 
            "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ffd600, stop:1 #ffc107)"
        )
        settings_btn.setFixedWidth(42)
        settings_btn.clicked.connect(self.settings_requested.emit)
        
        button_row.addWidget(upload_btn)
        button_row.addWidget(cnn_btn)
        button_row.addWidget(settings_btn)
        
        return button_row
    
    def _create_analyze_button(self, border_radius: str) -> QPushButton:
        """Create the main analyze button."""
        analyze_btn = QPushButton("▶  Analyze Image")
        analyze_btn.setCursor(Qt.PointingHandCursor)
        analyze_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #d500f9, stop:1 #2979ff);
                color: white; 
                border-radius: {border_radius}; 
                font-weight: bold;
                padding: 14px 24px;
                font-size: 15px;
                margin-top: 12px;
                border: none;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2979ff, stop:1 #d500f9);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #aa00ff, stop:1 #2962ff);
            }}
        """)
        analyze_btn.clicked.connect(self.analyze_requested.emit)
        return analyze_btn
    
    def _create_issue_bar(self) -> QFrame:
        """Create the bottom issue notification bar."""
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()
        border_radius = self.platform_detector.get_border_radius()
        
        issue_card = QFrame()
        issue_card.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff8373, stop:1 #ffd600); 
                color: white; 
                border-radius: {border_radius};
                border: none;
            }}
        """)
        issue_card.setFixedHeight(36)
        
        issue_layout = QHBoxLayout(issue_card)
        issue_layout.setContentsMargins(16, 0, 16, 0)
        
        issue_icon = QLabel("⚠️")
        issue_icon.setFont(QFont(font_family, 14))
        issue_icon.setStyleSheet("border: none;")
        
        issue_text = QLabel("1 Issue Detected")
        issue_text.setFont(QFont(font_family, 12, QFont.Bold))
        issue_text.setStyleSheet("border: none;")
        
        close_btn = QLabel("❌")
        close_btn.setFont(QFont(font_family, 14))
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet("border: none;")
        
        issue_layout.addWidget(issue_icon)
        issue_layout.addWidget(issue_text)
        issue_layout.addStretch()
        issue_layout.addWidget(close_btn)
        
        return issue_card
    
    def _on_theme_changed(self, colors: ColorScheme) -> None:
        """Handle theme change events."""
        self._apply_theme()
    
    def _apply_theme(self) -> None:
        """Apply current theme to the page."""
        colors = self.theme_manager.get_current_colors()
        self.setStyleSheet(f"background-color: {colors.bg_color};")
        
        # Update video widget theme
        if hasattr(self, 'video_widget'):
            self.video_widget.set_bg_color(colors.card_color)