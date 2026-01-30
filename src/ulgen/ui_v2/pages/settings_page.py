"""Settings page for v2 UI."""

from __future__ import annotations

from typing import Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QComboBox,
    QSpinBox, QPushButton, QCheckBox, QFormLayout
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ulgen.core.theme import ThemeManager, ColorScheme
from ulgen.utils.platform import PlatformDetector
from ulgen.services.settings_service import SettingsService
from ulgen.ui.components.cards import ResponsiveCard, create_card_with_theme


class SettingsPage(QWidget):
    """Settings page with persistence."""

    def __init__(self, theme_manager: ThemeManager, platform_detector: PlatformDetector,
                 settings_service: SettingsService, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.platform_detector = platform_detector
        self.settings_service = settings_service

        self._setup_ui()

        if self.theme_manager:
            self.theme_manager.theme_changed.connect(self._on_theme_changed)

    def _setup_ui(self) -> None:
        colors = self.theme_manager.get_current_colors()
        self.setStyleSheet(f"background-color: {colors.bg_color};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        layout.addLayout(self._create_header())
        layout.addWidget(self._create_settings_card())
        layout.addStretch()

    def _create_header(self) -> QHBoxLayout:
        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()

        platform_info = self.platform_detector.get_platform_info()

        header = QHBoxLayout()
        title = QLabel("SETTINGS")
        title.setFont(QFont(font_family, 22, QFont.Bold))
        title.setStyleSheet(f"color: {colors.primary_color}; border: none;")

        subtitle = QLabel("Application preferences and system options")
        subtitle.setFont(QFont(font_family, 12))
        subtitle.setStyleSheet(f"color: {colors.text_secondary}; border: none;")

        system_label = QLabel(f"Raspberry Pi 5 • {platform_info[0]}")
        system_label.setFont(QFont(font_family, 11))
        system_label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")

        left = QVBoxLayout()
        left.setSpacing(2)
        left.addWidget(title)
        left.addWidget(subtitle)
        left.addWidget(system_label)

        header.addLayout(left)
        header.addStretch()
        return header

    def _create_settings_card(self) -> ResponsiveCard:
        colors = self.theme_manager.get_current_colors()
        border_radius = self.platform_detector.get_border_radius()
        font_family = self.platform_detector.get_font_family()

        self.settings_card = create_card_with_theme(ResponsiveCard, colors, border_radius)
        layout = QVBoxLayout()

        title = QLabel("General")
        title.setFont(QFont(font_family, 15, QFont.Bold))
        title.setStyleSheet(f"color: {colors.text_color}; border: none;")
        layout.addWidget(title)

        snapshot_row = QHBoxLayout()
        snapshot_row.setSpacing(12)

        def make_snapshot(label_text: str, value_text: str) -> QFrame:
            frame = QFrame()
            frame.setStyleSheet(f"""
                QFrame {{
                    background: {colors.card_color};
                    border: 1px solid {colors.card_border};
                    border-radius: {border_radius};
                }}
            """)
            v = QVBoxLayout(frame)
            v.setContentsMargins(10, 8, 10, 8)
            v.setSpacing(2)

            label = QLabel(label_text)
            label.setFont(QFont(font_family, 10, QFont.Bold))
            label.setStyleSheet(f"color: {colors.text_secondary}; border: none;")

            value = QLabel(value_text)
            value.setFont(QFont(font_family, 13, QFont.Bold))
            value.setStyleSheet(f"color: {colors.text_color}; border: none;")

            v.addWidget(label)
            v.addWidget(value)
            return frame, value

        theme_card, self.snapshot_theme_value = make_snapshot("THEME", "System")
        telem_card, self.snapshot_telem_value = make_snapshot("TELEMETRY", "500 ms")
        video_card, self.snapshot_video_value = make_snapshot("VIDEO", "Camera 0")

        snapshot_row.addWidget(theme_card)
        snapshot_row.addWidget(telem_card)
        snapshot_row.addWidget(video_card)
        layout.addLayout(snapshot_row)

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignLeft)
        form.setFormAlignment(Qt.AlignLeft)

        # Theme
        self.theme_combo = QComboBox()
        self.theme_combo.addItem("System", "system")
        self.theme_combo.addItem("Light", "light")
        self.theme_combo.addItem("Dark", "dark")

        # Telemetry interval
        self.telemetry_spin = QSpinBox()
        self.telemetry_spin.setRange(200, 2000)
        self.telemetry_spin.setSingleStep(100)
        self.telemetry_spin.setSuffix(" ms")

        # Video device
        self.video_combo = QComboBox()
        self.video_combo.addItem("Camera 0", 0)
        self.video_combo.addItem("Camera 1", 1)
        self.video_combo.addItem("Camera 2", 2)
        self.video_combo.addItem("Camera 3", 3)

        # Debug
        self.debug_check = QCheckBox("Enable debug overlays")

        for widget in (self.theme_combo, self.telemetry_spin, self.video_combo, self.debug_check):
            widget.setFont(QFont(font_family, 12))

        input_style = f"""
            QComboBox, QSpinBox {{
                background: {colors.card_color};
                color: {colors.text_color};
                border: 1px solid {colors.card_border};
                border-radius: {border_radius};
                padding: 4px 8px;
            }}
            QComboBox::drop-down {{
                border: none;
            }}
        """
        self.theme_combo.setStyleSheet(input_style)
        self.telemetry_spin.setStyleSheet(input_style)
        self.video_combo.setStyleSheet(input_style)
        self.debug_check.setStyleSheet(f"color: {colors.text_color};")

        self.theme_label = QLabel("Theme")
        self.telemetry_label = QLabel("Telemetry interval")
        self.video_label = QLabel("Video device")
        for lbl in (self.theme_label, self.telemetry_label, self.video_label):
            lbl.setFont(QFont(font_family, 12, QFont.Bold))
            lbl.setStyleSheet(f"color: {colors.text_color}; border: none;")

        form.addRow(self.theme_label, self.theme_combo)
        form.addRow(self.telemetry_label, self.telemetry_spin)
        form.addRow(self.video_label, self.video_combo)
        form.addRow(QLabel(""), self.debug_check)

        layout.addLayout(form)

        # Buttons
        btn_row = QHBoxLayout()
        self.apply_btn = QPushButton("Apply")
        self.reset_btn = QPushButton("Reset to Defaults")

        for btn in (self.apply_btn, self.reset_btn):
            btn.setFont(QFont(font_family, 11, QFont.Bold))
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {colors.card_color};
                    color: {colors.text_color};
                    border-radius: {border_radius};
                    padding: 8px 14px;
                }}
                QPushButton:hover {{
                    background: {colors.accent_color};
                    color: white;
                }}
            """)

        btn_row.addStretch()
        btn_row.addWidget(self.apply_btn)
        btn_row.addWidget(self.reset_btn)

        layout.addSpacing(10)
        layout.addLayout(btn_row)

        self.settings_card.add_layout(layout)

        # Load persisted settings
        self._load_settings()

        # Connect actions
        self.apply_btn.clicked.connect(self._apply_settings)
        self.reset_btn.clicked.connect(self._reset_settings)

        return self.settings_card

    def _load_settings(self) -> None:
        settings = self.settings_service.all()
        theme = settings.get("theme", "system")
        interval = int(settings.get("telemetry_interval_ms", 500))
        video_device = int(settings.get("video_device", 0))
        show_debug = bool(settings.get("show_debug", False))

        idx = self.theme_combo.findData(theme)
        if idx >= 0:
            self.theme_combo.setCurrentIndex(idx)
        self.telemetry_spin.setValue(interval)
        vdx = self.video_combo.findData(video_device)
        if vdx >= 0:
            self.video_combo.setCurrentIndex(vdx)
        self.debug_check.setChecked(show_debug)

        self.snapshot_theme_value.setText(theme.capitalize())
        self.snapshot_telem_value.setText(f"{interval} ms")
        self.snapshot_video_value.setText(f"Camera {video_device}")

    def _apply_settings(self) -> None:
        theme_value = self.theme_combo.currentData()
        self.settings_service.set("theme", theme_value)
        self.settings_service.set("telemetry_interval_ms", self.telemetry_spin.value())
        self.settings_service.set("video_device", self.video_combo.currentData())
        self.settings_service.set("show_debug", self.debug_check.isChecked())

        # Apply theme immediately
        if self.theme_manager.current_theme != theme_value:
            self.theme_manager.set_theme(theme_value)

    def _reset_settings(self) -> None:
        self.settings_service.reset_to_defaults()
        self._load_settings()
        self._apply_settings()

    def _on_theme_changed(self, colors: ColorScheme) -> None:
        self.setStyleSheet(f"background-color: {colors.bg_color};")
        border_radius = self.platform_detector.get_border_radius()
        if hasattr(self, "settings_card"):
            self.settings_card.apply_theme(colors, border_radius)
        for lbl in (self.theme_label, self.telemetry_label, self.video_label):
            lbl.setStyleSheet(f"color: {colors.text_color}; border: none;")
        for btn in (self.apply_btn, self.reset_btn):
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {colors.card_color};
                    color: {colors.text_color};
                    border-radius: {border_radius};
                    padding: 8px 14px;
                }}
                QPushButton:hover {{
                    background: {colors.accent_color};
                    color: white;
                }}
            """)

        # Input readability in light mode
        input_style = f"""
            QComboBox, QSpinBox {{
                background: {colors.card_color};
                color: {colors.text_color};
                border: 1px solid {colors.card_border};
                border-radius: {border_radius};
                padding: 4px 8px;
            }}
            QComboBox::drop-down {{
                border: none;
            }}
        """
        self.theme_combo.setStyleSheet(input_style)
        self.telemetry_spin.setStyleSheet(input_style)
        self.video_combo.setStyleSheet(input_style)
        self.debug_check.setStyleSheet(f"color: {colors.text_color};")

        for value in (self.snapshot_theme_value, self.snapshot_telem_value, self.snapshot_video_value):
            value.setStyleSheet(f"color: {colors.text_color}; border: none;")
