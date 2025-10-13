"""UI pages module for the ULGEN GUI application.

This module contains all the application pages including the main dashboard
and drone telemetry page.
"""

from .main_page import MainPage
from .drone_page import DronePage

__all__ = ["MainPage", "DronePage"]