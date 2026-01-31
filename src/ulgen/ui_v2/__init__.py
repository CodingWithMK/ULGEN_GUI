"""UI v2.1 package - Professional modern interface for ULGEN.

This package contains the v2.1 user interface components including:
- Sidebar navigation
- System info navbar
- Dashboard, Vehicle, Drone, and Settings pages
- Reusable card components
"""

__version__ = "2.1.0"

from .components import (
    Card,
    TitledCard,
    MetricCard,
    StatusCard,
    Sidebar,
    SystemInfoNavbar,
)
from .pages import (
    DashboardPage,
    VehiclePage,
    DronePage,
    SettingsPage,
)

__all__ = [
    # Components
    "Card",
    "TitledCard",
    "MetricCard",
    "StatusCard",
    "Sidebar",
    "SystemInfoNavbar",
    # Pages
    "DashboardPage",
    "VehiclePage",
    "DronePage",
    "SettingsPage",
]
