"""Sidebar navigation for UI v2.1.

Professional sidebar with navigation buttons (icon + text), theme toggle, and project info.
Industrial/Military aesthetic with clear labeling.
"""

from __future__ import annotations

from typing import Optional, List

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
    QSizePolicy,
    QMenu,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction

from ulgen.core.theme import ThemeManager, ColorScheme, ThemeType
from ulgen.utils.platform import PlatformDetector


class NavButton(QPushButton):
    """Navigation button with icon and text label."""

    def __init__(
        self,
        icon_text: str,
        label: str,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self._icon = icon_text
        self._label = label

        self.setText(f"  {icon_text}    {label}")
        self.setToolTip(label)
        self.setFixedHeight(48)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)

        self._is_active = False

    def set_active(self, active: bool) -> None:
        """Set button active state."""
        self._is_active = active
        self.setChecked(active)

    def get_icon(self) -> str:
        """Get the icon text."""
        return self._icon

    def get_label(self) -> str:
        """Get the label text."""
        return self._label


class Sidebar(QWidget):
    """Professional sidebar navigation component.

    Features:
    - Navigation buttons with icons + text labels for Dashboard, Vehicle, Drone, Settings
    - Theme toggle with icon + text
    - Project info at bottom
    - Industrial/Military aesthetic
    """

    page_requested = Signal(int)
    theme_change_requested = Signal(str)

    # Page indices
    PAGE_DASHBOARD = 0
    PAGE_VEHICLE = 1
    PAGE_DRONE = 2
    PAGE_SETTINGS = 3

    # Icon mapping (using Unicode symbols for cross-platform compatibility)
    ICONS = {
        "dashboard": "⊞",  # Grid/dashboard icon
        "vehicle": "⬡",  # Hexagon for vehicle
        "drone": "✈",  # Airplane for drone
        "settings": "⚙",  # Gear for settings
        "light": "☀",  # Sun for light mode
        "dark": "☾",  # Moon for dark mode
    }

    def __init__(
        self,
        theme_manager: ThemeManager,
        platform_detector: PlatformDetector,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent)

        self.theme_manager = theme_manager
        self.platform_detector = platform_detector

        self.setFixedWidth(200)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)

        self._current_page = 0
        self._nav_buttons: List[NavButton] = []

        self._setup_ui()
        self._connect_signals()
        self._apply_theme()

    def _setup_ui(self) -> None:
        """Setup sidebar UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 20, 12, 20)
        layout.setSpacing(6)

        # Logo/Brand header
        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)

        self._logo = QLabel("U")
        self._logo.setObjectName("sidebar_logo")
        self._logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._logo.setFixedSize(44, 44)
        header_layout.addWidget(self._logo)

        self._brand_name = QLabel("ULGEN")
        self._brand_name.setObjectName("brand_name")
        header_layout.addWidget(self._brand_name)

        header_layout.addStretch()

        layout.addLayout(header_layout)

        layout.addSpacing(28)

        # Section label
        self._nav_label = QLabel("NAVIGATION")
        self._nav_label.setObjectName("section_label")
        layout.addWidget(self._nav_label)

        layout.addSpacing(8)

        # Navigation buttons with icons + text
        nav_items = [
            (self.ICONS["dashboard"], "Dashboard", self.PAGE_DASHBOARD),
            (self.ICONS["vehicle"], "Vehicle", self.PAGE_VEHICLE),
            (self.ICONS["drone"], "Drone", self.PAGE_DRONE),
            (self.ICONS["settings"], "Settings", self.PAGE_SETTINGS),
        ]

        for icon, label, page_idx in nav_items:
            btn = NavButton(icon, label, self)
            btn.clicked.connect(lambda checked, idx=page_idx: self._on_nav_click(idx))
            self._nav_buttons.append(btn)
            layout.addWidget(btn)

        # Set dashboard as active by default
        self._nav_buttons[0].set_active(True)

        layout.addStretch()

        # Separator
        separator = QFrame()
        separator.setFixedHeight(1)
        separator.setObjectName("sidebar_separator")
        layout.addWidget(separator)

        layout.addSpacing(12)

        # Theme section label
        self._theme_label = QLabel("APPEARANCE")
        self._theme_label.setObjectName("section_label")
        layout.addWidget(self._theme_label)

        layout.addSpacing(8)

        # Theme toggle button with icon + text
        self._theme_btn = QPushButton()
        self._theme_btn.setObjectName("theme_button")
        self._theme_btn.setFixedHeight(44)
        self._theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._theme_btn.clicked.connect(self._show_theme_menu)
        layout.addWidget(self._theme_btn)

        layout.addSpacing(20)

        # Separator before version info
        separator2 = QFrame()
        separator2.setFixedHeight(1)
        separator2.setObjectName("sidebar_separator")
        layout.addWidget(separator2)

        layout.addSpacing(12)

        # Version and project info
        self._project_info = QLabel("ULGEN v2.1")
        self._project_info.setObjectName("project_info")
        self._project_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._project_info)

        self._project_desc = QLabel("AI-Driven Exploration")
        self._project_desc.setObjectName("project_desc")
        self._project_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._project_desc)

    def _connect_signals(self) -> None:
        """Connect signals."""
        self.theme_manager.theme_changed.connect(self._apply_theme)

    def _on_nav_click(self, page_index: int) -> None:
        """Handle navigation button click."""
        if page_index == self._current_page:
            return

        # Update button states
        for i, btn in enumerate(self._nav_buttons):
            btn.set_active(i == page_index)

        self._current_page = page_index
        self.page_requested.emit(page_index)

    def _show_theme_menu(self) -> None:
        """Show theme selection menu."""
        menu = QMenu(self)

        colors = self.theme_manager.get_current_colors()
        font_family = self.platform_detector.get_font_family()

        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: 6px;
                padding: 6px;
                font-family: {font_family};
            }}
            QMenu::item {{
                color: {colors.text_color};
                padding: 10px 20px;
                border-radius: 4px;
                font-size: 13px;
            }}
            QMenu::item:selected {{
                background-color: {colors.primary_color};
                color: #000000;
            }}
        """)

        current = self.theme_manager.current_theme

        themes = [
            (f"{self.ICONS['light']}  Light Mode", ThemeType.LIGHT),
            (f"{self.ICONS['dark']}  Dark Mode", ThemeType.DARK),
            ("⚡  System Default", ThemeType.SYSTEM),
        ]

        for name, theme_type in themes:
            prefix = "● " if current == theme_type else "   "
            action = QAction(f"{prefix}{name}", self)
            action.triggered.connect(lambda checked, t=theme_type: self._set_theme(t))
            menu.addAction(action)

        # Position menu to the right of button
        pos = self._theme_btn.mapToGlobal(self._theme_btn.rect().topRight())
        pos.setX(pos.x() + 8)
        menu.exec(pos)

    def _set_theme(self, theme: str) -> None:
        """Set theme and emit signal."""
        self.theme_manager.set_theme(theme)
        self.theme_change_requested.emit(theme)

    def set_current_page(self, page_index: int) -> None:
        """Set current page externally."""
        for i, btn in enumerate(self._nav_buttons):
            btn.set_active(i == page_index)
        self._current_page = page_index

    def _apply_theme(self, colors: Optional[ColorScheme] = None) -> None:
        """Apply theme to sidebar."""
        if colors is None:
            colors = self.theme_manager.get_current_colors()

        font_family = self.platform_detector.get_font_family()

        # Sidebar background
        self.setStyleSheet(f"""
            Sidebar {{
                background-color: {colors.card_color};
                border-right: 1px solid {colors.card_border};
            }}
        """)

        # Logo
        self._logo.setStyleSheet(f"""
            QLabel {{
                background-color: {colors.primary_color};
                color: #000000;
                font-family: {font_family};
                font-size: 22px;
                font-weight: 700;
                border-radius: 8px;
                border: none;
            }}
        """)

        # Brand name
        self._brand_name.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 18px;
                font-weight: 700;
                border: none;
                background: transparent;
            }}
        """)

        # Section labels
        for label in [self._nav_label, self._theme_label]:
            label.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_secondary};
                    font-family: {font_family};
                    font-size: 10px;
                    font-weight: 600;
                    letter-spacing: 1px;
                    border: none;
                    background: transparent;
                }}
            """)

        # Nav buttons
        for btn in self._nav_buttons:
            is_active = btn.isChecked()

            if is_active:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {colors.primary_color};
                        color: #000000;
                        font-family: {font_family};
                        font-size: 14px;
                        font-weight: 600;
                        text-align: left;
                        padding-left: 12px;
                        border: none;
                        border-radius: 6px;
                    }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: transparent;
                        color: {colors.text_secondary};
                        font-family: {font_family};
                        font-size: 14px;
                        font-weight: 500;
                        text-align: left;
                        padding-left: 12px;
                        border: none;
                        border-radius: 6px;
                    }}
                    QPushButton:hover {{
                        background-color: {colors.bg_color};
                        color: {colors.text_color};
                    }}
                """)

        # Separators
        for sep in self.findChildren(QFrame, "sidebar_separator"):
            sep.setStyleSheet(f"""
                QFrame {{
                    background-color: {colors.card_border};
                    border: none;
                }}
            """)

        # Theme button
        theme = self.theme_manager.get_theme()
        if theme == ThemeType.DARK:
            theme_text = f"  {self.ICONS['dark']}    Dark Mode"
        else:
            theme_text = f"  {self.ICONS['light']}    Light Mode"

        self._theme_btn.setText(theme_text)
        self._theme_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {colors.text_secondary};
                font-family: {font_family};
                font-size: 13px;
                font-weight: 500;
                text-align: left;
                padding-left: 12px;
                border: 1px solid {colors.card_border};
                border-radius: 6px;
            }}
            QPushButton:hover {{
                background-color: {colors.bg_color};
                color: {colors.text_color};
                border-color: {colors.primary_color};
            }}
        """)

        # Project info
        self._project_info.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-family: {font_family};
                font-size: 12px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        self._project_desc.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_secondary};
                font-family: {font_family};
                font-size: 10px;
                font-weight: 400;
                border: none;
                background: transparent;
            }}
        """)
