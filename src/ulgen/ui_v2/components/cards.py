"""Base card components for UI v2.1.

Professional, clean card components with consistent styling.
"""

from __future__ import annotations

from typing import Optional

from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QWidget,
    QSizePolicy,
    QGraphicsDropShadowEffect,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor

from ulgen.core.theme import ColorScheme


class Card(QFrame):
    """Base card component with professional styling.

    A clean, minimal card with optional shadow and responsive behavior.
    """

    clicked = Signal()

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        with_shadow: bool = False,
    ) -> None:
        super().__init__(parent)

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setFrameShape(QFrame.Shape.NoFrame)

        self._main_layout = QVBoxLayout(self)
        self._main_layout.setContentsMargins(20, 20, 20, 20)
        self._main_layout.setSpacing(14)

        self._with_shadow = with_shadow
        self._colors: Optional[ColorScheme] = None

    def add_widget(self, widget: QWidget, stretch: int = 0) -> None:
        """Add widget to card layout."""
        self._main_layout.addWidget(widget, stretch)

    def add_layout(self, layout, stretch: int = 0) -> None:
        """Add layout to card layout."""
        self._main_layout.addLayout(layout, stretch)

    def add_stretch(self, stretch: int = 1) -> None:
        """Add stretch to layout."""
        self._main_layout.addStretch(stretch)

    def set_spacing(self, spacing: int) -> None:
        """Set layout spacing."""
        self._main_layout.setSpacing(spacing)

    def set_margins(self, left: int, top: int, right: int, bottom: int) -> None:
        """Set layout margins."""
        self._main_layout.setContentsMargins(left, top, right, bottom)

    def apply_theme(self, colors: ColorScheme, border_radius: str = "8px") -> None:
        """Apply theme colors to card."""
        self._colors = colors

        self.setStyleSheet(f"""
            Card {{
                background-color: {colors.card_color};
                border: 1px solid {colors.card_border};
                border-radius: {border_radius};
            }}
        """)

        if self._with_shadow:
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(20)
            shadow.setXOffset(0)
            shadow.setYOffset(4)
            shadow.setColor(QColor(0, 0, 0, 30))
            self.setGraphicsEffect(shadow)


class TitledCard(Card):
    """Card with a title header."""

    def __init__(
        self,
        title: str,
        subtitle: Optional[str] = None,
        parent: Optional[QWidget] = None,
        with_shadow: bool = False,
    ) -> None:
        super().__init__(parent, with_shadow)

        self._title = title
        self._subtitle = subtitle

        # Header
        self._header_layout = QVBoxLayout()
        self._header_layout.setSpacing(2)

        self._title_label = QLabel(title)
        self._title_label.setObjectName("card_title")
        self._header_layout.addWidget(self._title_label)

        if subtitle:
            self._subtitle_label = QLabel(subtitle)
            self._subtitle_label.setObjectName("card_subtitle")
            self._header_layout.addWidget(self._subtitle_label)
        else:
            self._subtitle_label = None

        self._main_layout.insertLayout(0, self._header_layout)

        # Content area
        self._content_layout = QVBoxLayout()
        self._content_layout.setSpacing(8)
        self._main_layout.addLayout(self._content_layout, 1)

    def add_content(self, widget: QWidget, stretch: int = 0) -> None:
        """Add widget to content area."""
        self._content_layout.addWidget(widget, stretch)

    def add_content_layout(self, layout, stretch: int = 0) -> None:
        """Add layout to content area."""
        self._content_layout.addLayout(layout, stretch)

    def apply_theme(self, colors: ColorScheme, border_radius: str = "8px") -> None:
        """Apply theme to titled card."""
        super().apply_theme(colors, border_radius)

        self._title_label.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-size: 16px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        if self._subtitle_label:
            self._subtitle_label.setStyleSheet(f"""
                QLabel {{
                    color: {colors.text_secondary};
                    font-size: 12px;
                    font-weight: 400;
                    border: none;
                    background: transparent;
                }}
            """)


class MetricCard(Card):
    """Compact card for displaying a single metric."""

    def __init__(
        self,
        label: str,
        value: str = "--",
        unit: str = "",
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent, with_shadow=False)

        self.set_margins(16, 14, 16, 14)
        self.set_spacing(6)
        self.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum)

        self._label = QLabel(label.upper())
        self._label.setObjectName("metric_label")

        self._value_layout = QHBoxLayout()
        self._value_layout.setSpacing(4)

        self._value = QLabel(value)
        self._value.setObjectName("metric_value")

        self._unit = QLabel(unit)
        self._unit.setObjectName("metric_unit")

        self._value_layout.addWidget(self._value)
        self._value_layout.addWidget(self._unit)
        self._value_layout.addStretch()

        self._main_layout.addWidget(self._label)
        self._main_layout.addLayout(self._value_layout)

    def set_value(self, value: str) -> None:
        """Update the metric value."""
        self._value.setText(value)

    def set_unit(self, unit: str) -> None:
        """Update the unit label."""
        self._unit.setText(unit)

    def apply_theme(self, colors: ColorScheme, border_radius: str = "6px") -> None:
        """Apply theme to metric card."""
        super().apply_theme(colors, border_radius)

        self._label.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_secondary};
                font-size: 11px;
                font-weight: 600;
                letter-spacing: 0.5px;
                border: none;
                background: transparent;
            }}
        """)

        self._value.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-size: 24px;
                font-weight: 700;
                border: none;
                background: transparent;
            }}
        """)

        self._unit.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_secondary};
                font-size: 14px;
                font-weight: 400;
                border: none;
                background: transparent;
            }}
        """)


class StatusCard(Card):
    """Card for displaying status with an indicator."""

    def __init__(
        self,
        label: str,
        status: str = "Unknown",
        is_good: bool = True,
        parent: Optional[QWidget] = None,
    ) -> None:
        super().__init__(parent, with_shadow=False)

        self.set_margins(16, 14, 16, 14)
        self.set_spacing(8)
        self.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum)

        self._is_good = is_good

        self._label = QLabel(label)
        self._label.setObjectName("status_label")

        self._status_layout = QHBoxLayout()
        self._status_layout.setSpacing(6)

        self._indicator = QFrame()
        self._indicator.setFixedSize(8, 8)
        self._indicator.setObjectName("status_indicator")

        self._status = QLabel(status)
        self._status.setObjectName("status_value")

        self._status_layout.addWidget(self._indicator)
        self._status_layout.addWidget(self._status)
        self._status_layout.addStretch()

        self._main_layout.addWidget(self._label)
        self._main_layout.addLayout(self._status_layout)

    def set_status(self, status: str, is_good: bool = True) -> None:
        """Update status text and indicator."""
        self._status.setText(status)
        self._is_good = is_good
        if self._colors:
            self._update_indicator_color()

    def _update_indicator_color(self) -> None:
        """Update indicator color based on status."""
        if not self._colors:
            return
        color = (
            self._colors.success_color if self._is_good else self._colors.danger_color
        )
        self._indicator.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 4px;
                border: none;
            }}
        """)

    def apply_theme(self, colors: ColorScheme, border_radius: str = "6px") -> None:
        """Apply theme to status card."""
        self._colors = colors
        super().apply_theme(colors, border_radius)

        self._label.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_secondary};
                font-size: 12px;
                font-weight: 500;
                border: none;
                background: transparent;
            }}
        """)

        self._status.setStyleSheet(f"""
            QLabel {{
                color: {colors.text_color};
                font-size: 15px;
                font-weight: 600;
                border: none;
                background: transparent;
            }}
        """)

        self._update_indicator_color()
