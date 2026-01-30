"""Navigation sidebar for v2 UI (Vehicle / Drone / Settings)."""

from typing import Optional

from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QMenu
from PySide6.QtCore import Qt, Signal, QPoint
from PySide6.QtGui import QFont, QAction, QCursor

from ulgen.core.theme import ThemeManager, ColorScheme
from ulgen.utils.platform import PlatformDetector


def make_icon_button(icon_text: str, color: str = "white", bg_color: str = "#333333") -> QPushButton:
    btn = QPushButton(icon_text)
    btn.setFont(QFont("Arial", 20, QFont.Bold))
    btn.setFixedSize(48, 48)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(f"""
        QPushButton {{
            background-color: {bg_color};
            color: {color};
            border-radius: 16px;
            border: none;
        }}
        QPushButton:hover {{
            background-color: #ffe082;
            color: #333;
        }}
    """)
    return btn


class NavigationSidebarV2(QWidget):
    """v2 sidebar with three pages and theme menu."""

    page_requested = Signal(int)
    theme_change_requested = Signal(str)

    def __init__(self, theme_manager: ThemeManager, platform_detector: PlatformDetector, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.platform_detector = platform_detector

        self._setup_ui()
        if self.theme_manager:
            self.theme_manager.theme_changed.connect(self._on_theme_changed)

    def _setup_ui(self) -> None:
        self.setFixedWidth(80)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 20, 0, 20)
        self.layout.setSpacing(20)
        self.layout.setAlignment(Qt.AlignHCenter)

        self._create_navigation_buttons()
        self.layout.addStretch()
        self._create_control_buttons()
        self._apply_theme()

    def _create_navigation_buttons(self) -> None:
        colors = self.theme_manager.get_current_colors()
        self.vehicle_btn = make_icon_button("🚗", colors.primary_color, colors.bg_color)
        self.vehicle_btn.setToolTip("Vehicle")
        self.vehicle_btn.clicked.connect(lambda: self.page_requested.emit(0))

        self.drone_btn = make_icon_button("🛸", colors.accent_color, colors.bg_color)
        self.drone_btn.setToolTip("Drone")
        self.drone_btn.clicked.connect(lambda: self.page_requested.emit(1))

        self.settings_btn = make_icon_button("⚙️", colors.gray_color, colors.bg_color)
        self.settings_btn.setToolTip("Settings")
        self.settings_btn.clicked.connect(lambda: self.page_requested.emit(2))

        self.layout.addWidget(self.vehicle_btn)
        self.layout.addWidget(self.drone_btn)
        self.layout.addWidget(self.settings_btn)

    def _create_control_buttons(self) -> None:
        colors = self.theme_manager.get_current_colors()
        self.power_btn = make_icon_button("🔋", colors.primary_color, colors.bg_color)
        self.power_btn.setToolTip("Power")

        self.theme_btn = make_icon_button("🎨", colors.gray_color, colors.bg_color)
        self.theme_btn.setToolTip("Theme")
        self.theme_btn.setContextMenuPolicy(Qt.CustomContextMenu)
        self.theme_btn.customContextMenuRequested.connect(self._show_theme_menu)
        self.theme_btn.clicked.connect(self._show_theme_menu_from_click)

        self.layout.addWidget(self.power_btn)
        self.layout.addWidget(self.theme_btn)

    def _show_theme_menu_from_click(self) -> None:
        sender = self.sender()
        if sender:
            pos = sender.mapToGlobal(sender.rect().bottomLeft())
            self._show_theme_menu(pos)

    def _show_theme_menu(self, position: Optional[QPoint] = None) -> None:
        colors = self.theme_manager.get_current_colors()
        border_radius = self.platform_detector.get_border_radius()

        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {colors.card_color};
                color: {colors.text_color};
                border: 1px solid {colors.card_border};
                border-radius: {border_radius};
                padding: 5px;
            }}
            QMenu::item {{
                padding: 5px 25px 5px 25px;
                border-radius: 3px;
                border: none;
            }}
            QMenu::item:selected {{
                background-color: {colors.accent_color};
                color: white;
            }}
        """)

        system_action = QAction("System Theme", self)
        light_action = QAction("Light Theme", self)
        dark_action = QAction("Dark Theme", self)

        current_theme = self.theme_manager.current_theme
        if current_theme == "system":
            system_action.setCheckable(True)
            system_action.setChecked(True)
        elif current_theme == "light":
            light_action.setCheckable(True)
            light_action.setChecked(True)
        else:
            dark_action.setCheckable(True)
            dark_action.setChecked(True)

        menu.addAction(system_action)
        menu.addAction(light_action)
        menu.addAction(dark_action)

        system_action.triggered.connect(lambda: self._change_theme("system"))
        light_action.triggered.connect(lambda: self._change_theme("light"))
        dark_action.triggered.connect(lambda: self._change_theme("dark"))

        if position:
            menu.exec(position)
        else:
            menu.exec(QCursor.pos())

    def _change_theme(self, theme: str) -> None:
        if self.theme_manager.current_theme != theme:
            self.theme_manager.set_theme(theme)
            self.theme_change_requested.emit(theme)

    def _on_theme_changed(self, colors: ColorScheme) -> None:
        self._apply_theme()

    def _apply_theme(self) -> None:
        colors = self.theme_manager.get_current_colors()
        self.setStyleSheet(f"""
            NavigationSidebarV2 {{
                background: {colors.bg_color};
                border-right: 1px solid {colors.card_border};
            }}
        """)
        if hasattr(self, "vehicle_btn"):
            self._update_button_colors()

    def _update_button_colors(self) -> None:
        colors = self.theme_manager.get_current_colors()
        self.vehicle_btn.setStyleSheet(self._get_button_style("🚗", colors.primary_color, colors.bg_color))
        self.drone_btn.setStyleSheet(self._get_button_style("🛸", colors.accent_color, colors.bg_color))
        self.settings_btn.setStyleSheet(self._get_button_style("⚙️", colors.gray_color, colors.bg_color))
        self.power_btn.setStyleSheet(self._get_button_style("🔋", colors.primary_color, colors.bg_color))
        self.theme_btn.setStyleSheet(self._get_button_style("🎨", colors.gray_color, colors.bg_color))

    def _get_button_style(self, icon_text: str, color: str, bg_color: str) -> str:
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: {color};
                border-radius: 16px;
                border: none;
            }}
            QPushButton:hover {{
                background-color: #ffe082;
                color: #333;
            }}
        """
