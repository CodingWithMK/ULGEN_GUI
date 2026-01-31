"""Pages package for UI v2.1.

Contains all page components for the ULGEN v2.1 interface.
"""

from .dashboard_page import DashboardPage
from .vehicle_page import VehiclePage
from .drone_page import DronePage
from .settings_page import SettingsPage

__all__ = [
    "DashboardPage",
    "VehiclePage",
    "DronePage",
    "SettingsPage",
]
