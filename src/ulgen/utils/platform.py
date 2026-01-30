"""Platform detection utilities.

This module provides platform-aware functionality for the ULGEN GUI application,
handling OS-specific font families, styling, and hardware telemetry helpers.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple
import os
import platform
import re
import shutil
import subprocess


@dataclass(frozen=True)
class HardwareSnapshot:
    """Snapshot of host hardware metrics."""

    battery_percent: Optional[int]
    cpu_temp_c: Optional[float]
    cpu_load_percent: Optional[float]
    memory_used_percent: Optional[float]
    disk_used_percent: Optional[float]


class PlatformDetector:
    """Detects operating system and provides platform-specific configurations.

    This class encapsulates platform-specific behavior that was originally
    embedded in the main application class.
    """

    def __init__(self) -> None:
        """Initialize platform detector."""
        self.platform_name = platform.system()

    def get_font_family(self) -> str:
        """Get platform-appropriate font family.

        Returns:
            Font family string for the current platform
        """
        if self.platform_name == "Darwin":  # macOS
            return "SF Pro Display, -apple-system"
        elif self.platform_name == "Windows":
            return "Segoe UI"
        else:  # Linux and others
            return "Ubuntu, Noto Sans"

    def get_border_radius(self) -> str:
        """Get platform-appropriate border radius.

        Returns:
            Border radius string for the current platform
        """
        if self.platform_name == "Darwin":  # macOS
            return "12px"
        elif self.platform_name == "Windows":
            return "8px"
        else:  # Linux and others
            return "10px"

    def is_macos(self) -> bool:
        """Check if running on macOS."""
        return self.platform_name == "Darwin"

    def is_windows(self) -> bool:
        """Check if running on Windows."""
        return self.platform_name == "Windows"

    def is_linux(self) -> bool:
        """Check if running on Linux."""
        return self.platform_name == "Linux"

    def get_platform_info(self) -> Tuple[str, str, str]:
        """Get complete platform information.

        Returns:
            Tuple of (platform_name, font_family, border_radius)
        """
        return (
            self.platform_name,
            self.get_font_family(),
            self.get_border_radius(),
        )

    def get_device_model(self) -> str:
        """Get a human-readable device model name."""
        model = _read_device_model()
        if model:
            return model
        machine = platform.machine()
        return machine or self.platform_name

    def get_hardware_snapshot(self) -> HardwareSnapshot:
        """Collect a snapshot of host hardware metrics.

        Returns:
            HardwareSnapshot with available hardware telemetry.
        """
        return HardwareSnapshot(
            battery_percent=_read_battery_percent(self.platform_name),
            cpu_temp_c=_read_cpu_temp_c(),
            cpu_load_percent=_read_cpu_load_percent(),
            memory_used_percent=_read_memory_used_percent(),
            disk_used_percent=_read_disk_used_percent(),
        )


def _read_battery_percent(platform_name: str) -> Optional[int]:
    if platform_name == "Darwin":
        return _read_macos_battery_percent()
    if platform_name == "Linux":
        return _read_linux_battery_percent()
    return None


def _read_linux_battery_percent() -> Optional[int]:
    power_path = Path("/sys/class/power_supply")
    if not power_path.exists():
        return None
    for capacity_path in sorted(power_path.glob("BAT*/capacity")):
        try:
            value = capacity_path.read_text().strip()
            if value.isdigit():
                return int(value)
        except OSError:
            continue
    return None


def _read_macos_battery_percent() -> Optional[int]:
    try:
        result = subprocess.run(
            ["pmset", "-g", "batt"], capture_output=True, text=True, check=False
        )
    except OSError:
        return None
    match = re.search(r"(\d+)%", result.stdout)
    if match:
        return int(match.group(1))
    return None


def _read_cpu_temp_c() -> Optional[float]:
    thermal_root = Path("/sys/class/thermal")
    if thermal_root.exists():
        for temp_path in sorted(thermal_root.glob("thermal_zone*/temp")):
            try:
                raw = temp_path.read_text().strip()
                value = float(raw)
                if value > 1000:
                    return value / 1000.0
                return value
            except (OSError, ValueError):
                continue

    if platform.system() == "Darwin":
        return _read_macos_cpu_temp()

    return None


def _read_macos_cpu_temp() -> Optional[float]:
    if shutil.which("powermetrics") is None:
        return None
    try:
        result = subprocess.run(
            ["powermetrics", "--samplers", "smc", "-n", "1"],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None

    match = re.search(r"CPU die temperature: (\d+\.\d+)", result.stdout)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
    return None


def _read_device_model() -> Optional[str]:
    model_path = Path("/proc/device-tree/model")
    if model_path.exists():
        try:
            return model_path.read_text().strip("\x00").strip()
        except OSError:
            return None

    if platform.system() == "Darwin":
        try:
            result = subprocess.run(
                ["sysctl", "-n", "hw.model"],
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError:
            return None
        model = result.stdout.strip()
        return model or None

    return None


def _read_cpu_load_percent() -> Optional[float]:
    try:
        load1, _, _ = os.getloadavg()
        cpu_count = os.cpu_count() or 1
        percent = (load1 / cpu_count) * 100.0
        return min(percent, 100.0)
    except (AttributeError, OSError):
        return None


def _read_memory_used_percent() -> Optional[float]:
    meminfo = Path("/proc/meminfo")
    if meminfo.exists():
        total = None
        available = None
        try:
            for line in meminfo.read_text().splitlines():
                if line.startswith("MemTotal:"):
                    total = int(line.split()[1])
                elif line.startswith("MemAvailable:"):
                    available = int(line.split()[1])
                if total is not None and available is not None:
                    break
        except OSError:
            total = None
        if total and available is not None and total > 0:
            used = total - available
            return (used / total) * 100.0

    if hasattr(os, "sysconf"):
        try:
            page_size = os.sysconf("SC_PAGE_SIZE")
            total_pages = os.sysconf("SC_PHYS_PAGES")
            avail_pages = os.sysconf("SC_AVPHYS_PAGES")
            total = page_size * total_pages
            available = page_size * avail_pages
            if total > 0:
                return ((total - available) / total) * 100.0
        except (ValueError, OSError, AttributeError):
            return None

    return None


def _read_disk_used_percent(path: str = "/") -> Optional[float]:
    try:
        usage = shutil.disk_usage(path)
    except OSError:
        return None
    if usage.total <= 0:
        return None
    return (usage.used / usage.total) * 100.0
