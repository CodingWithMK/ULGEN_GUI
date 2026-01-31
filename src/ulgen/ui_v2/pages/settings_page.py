"""Settings page for UI v2.1.

Settings page with theme selector, YOLO model selector, LLM model selector,
and UI scale slider.
"""

from __future__ import annotations

from typing import Optional

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QScrollArea,
    QSizePolicy,
    QComboBox,
    QSlider,
)
from PySide6.QtCore import Qt, Signal

from ulgen.core.theme import ThemeManager, ColorScheme, ThemeType
from ulgen.utils.platform import PlatformDetector


class SettingSection(QFrame):
    """A settings section with title and content."""

    def __init__(
        self,
        title: str,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.setObjectName("setting_section")

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(16, 16, 16, 16)
        self._layout.setSpacing(12)

        self._title = QLabel(title)
        self._title.setObjectName("section_title")
        self._layout.addWidget(self._title)

        self._content_layout = QVBoxLayout()
        self._content_layout.setSpacing(12)
        self._layout.addLayout(self._content_layout)

    def add_setting(self, widget: QWidget) -> None:
        """Add a setting widget to the section."""
        self._content_layout.addWidget(widget)

    def add_row(self, label: str, widget: QWidget) -> None:
        """Add a labeled setting row."""
        row = QHBoxLayout()
        row.setSpacing(12)

        label_widget = QLabel(label)
        label_widget.setObjectName("setting_label")
        row.addWidget(label_widget)

        row.addStretch()
        row.addWidget(widget)

        self._content_layout.addLayout(row)

    def apply_theme(self, colors: ColorScheme, font_family: str) -> None:
        """Apply theme to section."""
        self.setStyleSheet(f"""
            QFrame#setting_section {{
                background-color: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: 8px;
            }}
        """)

        self._title.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 14px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        for label in self.findChildren(QLabel, "setting_label"):
            label.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_color};
                    font-family: {font_family};
                    font-size: 12px;
                    border: none;
                    background: transparent;
                }}
            """)


class SettingsPage(QWidget):
    """Settings page with configuration options."""

    theme_changed = Signal(str)
    scale_changed = Signal(int)

    def __init__(
        self,
        theme_manager: ThemeManager,
        platform_detector: PlatformDetector,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.theme_manager = theme_manager
        self.platform_detector = platform_detector

        self._setup_ui()
        self._connect_signals()
        self._apply_theme()

    def _setup_ui(self) -> None:
        """Setup settings page UI."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setObjectName("settings_scroll")

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(20)

        # Page header
        header = QVBoxLayout()
        header.setSpacing(4)

        self._page_title = QLabel("Settings")
        self._page_title.setObjectName("page_title")
        header.addWidget(self._page_title)

        self._page_subtitle = QLabel("Configure application preferences")
        self._page_subtitle.setObjectName("page_subtitle")
        header.addWidget(self._page_subtitle)

        content_layout.addLayout(header)

        # Settings grid
        settings_grid = QHBoxLayout()
        settings_grid.setSpacing(20)

        # Left column (settings sections)
        left_column = QVBoxLayout()
        left_column.setSpacing(16)

        # Appearance section
        self._appearance_section = SettingSection("Appearance")

        # Theme selector
        self._theme_combo = QComboBox()
        self._theme_combo.setObjectName("theme_combo")
        self._theme_combo.addItem("Light", ThemeType.LIGHT)
        self._theme_combo.addItem("Dark", ThemeType.DARK)
        self._theme_combo.addItem("System", ThemeType.SYSTEM)
        self._theme_combo.setFixedWidth(150)
        self._theme_combo.currentIndexChanged.connect(self._on_theme_change)

        # Set current theme
        current_theme = self.theme_manager.get_theme()
        for i in range(self._theme_combo.count()):
            if self._theme_combo.itemData(i) == current_theme:
                self._theme_combo.setCurrentIndex(i)
                break

        self._appearance_section.add_row("Theme", self._theme_combo)

        # UI Scale slider
        scale_layout = QVBoxLayout()
        scale_layout.setSpacing(4)

        scale_row = QHBoxLayout()
        scale_label = QLabel("UI Scale")
        scale_label.setObjectName("setting_label")
        scale_row.addWidget(scale_label)
        scale_row.addStretch()

        self._scale_value = QLabel("100%")
        self._scale_value.setObjectName("scale_value")
        scale_row.addWidget(self._scale_value)

        scale_layout.addLayout(scale_row)

        self._scale_slider = QSlider(Qt.Orientation.Horizontal)
        self._scale_slider.setObjectName("scale_slider")
        self._scale_slider.setRange(75, 150)
        self._scale_slider.setValue(100)
        self._scale_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self._scale_slider.setTickInterval(25)
        self._scale_slider.valueChanged.connect(self._on_scale_change)

        scale_layout.addWidget(self._scale_slider)

        scale_widget = QWidget()
        scale_widget.setLayout(scale_layout)
        self._appearance_section.add_setting(scale_widget)

        left_column.addWidget(self._appearance_section)

        # AI Models section
        self._models_section = SettingSection("AI Models")

        # YOLO model selector
        self._yolo_combo = QComboBox()
        self._yolo_combo.setObjectName("yolo_combo")
        self._yolo_combo.addItem("YOLOv8n (Nano)", "yolov8n")
        self._yolo_combo.addItem("YOLOv8s (Small)", "yolov8s")
        self._yolo_combo.addItem("YOLOv8m (Medium)", "yolov8m")
        self._yolo_combo.addItem("YOLOv8l (Large)", "yolov8l")
        self._yolo_combo.addItem("YOLOv8x (Extra Large)", "yolov8x")
        self._yolo_combo.setFixedWidth(200)
        self._models_section.add_row("YOLO Model", self._yolo_combo)

        # LLM model selector
        self._llm_combo = QComboBox()
        self._llm_combo.setObjectName("llm_combo")
        self._llm_combo.addItem("Llama 3.2 8B", "llama-3.2-8b")
        self._llm_combo.addItem("Llama 3.2 3B", "llama-3.2-3b")
        self._llm_combo.addItem("Mistral 7B", "mistral-7b")
        self._llm_combo.addItem("Phi-3 Mini", "phi-3-mini")
        self._llm_combo.addItem("Gemma 2 2B", "gemma-2-2b")
        self._llm_combo.setFixedWidth(200)
        self._models_section.add_row("Local LLM", self._llm_combo)

        left_column.addWidget(self._models_section)

        # About section
        self._about_section = SettingSection("About")

        about_info = QLabel(
            "ULGEN (ÜLGEN) AI-Driven Exploration Dashboard\n"
            "Version 2.1\n\n"
            "A professional-grade desktop application for drone telemetry\n"
            "monitoring, real-time video streaming, and AI-powered analysis.\n\n"
            "Built with Python 3.10+ and PySide6 (Qt6)"
        )
        about_info.setObjectName("about_info")
        about_info.setWordWrap(True)
        self._about_section.add_setting(about_info)

        left_column.addWidget(self._about_section)
        left_column.addStretch()

        settings_grid.addLayout(left_column, 1)

        content_layout.addLayout(settings_grid, 1)

        scroll.setWidget(content)
        main_layout.addWidget(scroll)

    def _connect_signals(self) -> None:
        """Connect signals."""
        self.theme_manager.theme_changed.connect(self._apply_theme)

    def _on_theme_change(self, index: int) -> None:
        """Handle theme selection change."""
        theme = self._theme_combo.itemData(index)
        self.theme_manager.set_theme(theme)
        self.theme_changed.emit(str(theme))

    def _on_scale_change(self, value: int) -> None:
        """Handle UI scale change."""
        self._scale_value.setText(f"{value}%")
        self.scale_changed.emit(value)

    def _apply_theme(self, colors: Optional[ColorScheme] = None) -> None:
        """Apply theme to settings page."""
        if colors is None:
            colors = self.theme_manager.get_current_colors()

        font_family = self.platform_detector.get_font_family()

        self.setStyleSheet(f"""
            QWidget {{
                background-color: {colors.bg_color};
            }}
            QScrollArea#settings_scroll {{
                background-color: transparent;
                border: none;
            }}
        """)

        self._page_title.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 24px;
                font-weight: 700;
                border: none;
                background: transparent;
            }}
        """)

        self._page_subtitle.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_secondary};
                font-family: {font_family};
                font-size: 13px;
                border: none;
                background: transparent;
            }}
        """)

        # Apply to sections
        self._appearance_section.apply_theme(colors, font_family)
        self._models_section.apply_theme(colors, font_family)
        self._about_section.apply_theme(colors, font_family)

        # Combo boxes
        combo_style = f"""
            QComboBox {{
                background-color: {colors.bg_color};
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 12px;
                border: 1px solid {colors.card_border};
                border-radius: 6px;
                padding: 6px 10px;
            }}
            QComboBox:hover {{
                border-color: {colors.primary_color};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 24px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {colors.card_color};
                color: {colors.text_color};
                selection-background-color: {colors.primary_color};
                selection-color: #000000;
                border: 1px solid {colors.card_border};
                border-radius: 4px;
            }}
        """
        self._theme_combo.setStyleSheet(combo_style)
        self._yolo_combo.setStyleSheet(combo_style)
        self._llm_combo.setStyleSheet(combo_style)

        # Scale slider
        self._scale_slider.setStyleSheet(f"""
            QSlider::groove:horizontal {{
                height: 6px;
                background-color: {colors.bg_color};
                border: 1px solid {colors.card_border};
                border-radius: 3px;
            }}
            QSlider::handle:horizontal {{
                width: 16px;
                height: 16px;
                background-color: {colors.primary_color};
                border-radius: 8px;
                margin: -5px 0;
            }}
            QSlider::sub-page:horizontal {{
                background-color: {colors.primary_color};
                border-radius: 3px;
            }}
        """)

        self._scale_value.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 12px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        # About info
        about_info = self.findChild(QLabel, "about_info")
        if about_info:
            about_info.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_secondary};
                    font-family: {font_family};
                    font-size: 12px;
                    line-height: 1.5;
                    border: none;
                    background: transparent;
                }}
            """)
