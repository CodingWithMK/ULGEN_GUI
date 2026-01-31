"""System monitoring service for real-time PC metrics.

Provides live monitoring of CPU, memory, disk, battery, and network statistics
with configurable update intervals.
"""

from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

from PySide6.QtCore import QObject, QTimer, Signal


@dataclass
class SystemMetrics:
    """Current system metrics snapshot."""

    # CPU
    cpu_percent: float
    cpu_temp_c: Optional[float]

    # Memory
    memory_percent: float
    memory_used_gb: float
    memory_total_gb: float

    # Disk
    disk_percent: float
    disk_used_gb: float
    disk_total_gb: float

    # Battery
    battery_percent: Optional[int]
    battery_charging: bool

    # Network
    network_download_speed: float  # MB/s
    network_upload_speed: float  # MB/s
    network_connected: bool

    # Platform
    platform_name: str
    device_model: str


class SystemMonitorService(QObject):
    """Real-time system monitoring service.

    Provides live metrics for CPU, memory, disk, battery, and network
    with configurable update intervals.
    """

    metrics_updated = Signal(SystemMetrics)

    def __init__(self, update_interval_ms: int = 5000) -> None:
        """Initialize system monitor.

        Args:
            update_interval_ms: Update interval in milliseconds (default 5000ms)
        """
        super().__init__()

        self._platform = platform.system()
        self._update_interval = update_interval_ms

        # Network tracking for speed calculation
        self._last_net_bytes_recv = 0
        self._last_net_bytes_sent = 0
        self._last_net_time = time.time()

        # Initialize network baseline
        recv, sent = self._read_network_bytes()
        self._last_net_bytes_recv = recv
        self._last_net_bytes_sent = sent

        # Timer for periodic updates
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._collect_metrics)

        self._is_running = False
        self._current_metrics: Optional[SystemMetrics] = None

        # Cached values (read once, don't change during runtime)
        self._cached_device_model: Optional[str] = None

    def start(self) -> None:
        """Start monitoring."""
        if not self._is_running:
            self._timer.start(self._update_interval)
            self._is_running = True
            self._collect_metrics()  # Immediate first collection

    def stop(self) -> None:
        """Stop monitoring."""
        if self._is_running:
            self._timer.stop()
            self._is_running = False

    def get_current_metrics(self) -> Optional[SystemMetrics]:
        """Get latest metrics snapshot."""
        return self._current_metrics

    def set_update_interval(self, interval_ms: int) -> None:
        """Change update interval.

        Args:
            interval_ms: New interval in milliseconds
        """
        self._update_interval = interval_ms
        if self._is_running:
            self._timer.setInterval(interval_ms)

    def _collect_metrics(self) -> None:
        """Collect all system metrics and emit signal."""
        # Read network bytes once per cycle (was being read 4 times!)
        current_net_recv, current_net_sent = self._read_network_bytes()
        current_net_time = time.time()

        # Read battery info once per cycle (was being read 2 times on macOS!)
        battery_percent, battery_charging = self._read_battery_info()

        # Calculate network speeds using pre-read values
        download_speed = self._calculate_download_speed(
            current_net_recv, current_net_time
        )
        upload_speed = self._calculate_upload_speed(current_net_sent, current_net_time)

        # Update network tracking for next cycle
        self._last_net_bytes_recv = current_net_recv
        self._last_net_bytes_sent = current_net_sent
        self._last_net_time = current_net_time

        metrics = SystemMetrics(
            cpu_percent=self._read_cpu_percent(),
            cpu_temp_c=self._read_cpu_temp(),
            memory_percent=self._read_memory_percent(),
            memory_used_gb=self._read_memory_used_gb(),
            memory_total_gb=self._read_memory_total_gb(),
            disk_percent=self._read_disk_percent(),
            disk_used_gb=self._read_disk_used_gb(),
            disk_total_gb=self._read_disk_total_gb(),
            battery_percent=battery_percent,
            battery_charging=battery_charging,
            network_download_speed=download_speed,
            network_upload_speed=upload_speed,
            network_connected=(current_net_recv + current_net_sent) > 0,
            platform_name=self._platform,
            device_model=self._read_device_model(),
        )

        self._current_metrics = metrics
        self.metrics_updated.emit(metrics)

    # CPU Methods
    def _read_cpu_percent(self) -> float:
        """Read CPU usage percentage."""
        try:
            load1, _, _ = os.getloadavg()
            cpu_count = os.cpu_count() or 1
            percent = (load1 / cpu_count) * 100.0
            return min(percent, 100.0)
        except (AttributeError, OSError):
            return 0.0

    def _read_cpu_temp(self) -> Optional[float]:
        """Read CPU temperature in Celsius."""
        # Linux
        thermal_root = Path("/sys/class/thermal")
        if thermal_root.exists():
            for temp_path in sorted(thermal_root.glob("thermal_zone*/temp")):
                try:
                    raw = temp_path.read_text().strip()
                    value = float(raw)
                    return value / 1000.0 if value > 1000 else value
                except (OSError, ValueError):
                    continue

        # macOS
        if self._platform == "Darwin":
            return self._read_macos_cpu_temp()

        return None

    def _read_macos_cpu_temp(self) -> Optional[float]:
        """Read CPU temperature on macOS.

        Note: Disabled because powermetrics requires sudo privileges which
        causes repeated password prompts every update cycle. Returns None
        to indicate CPU temperature is not available without elevated access.
        """
        # CPU temperature reading requires `sudo powermetrics` which prompts
        # for password on every call. Disabled for better user experience.
        # To re-enable, user would need passwordless sudo access to powermetrics.
        return None

    # Memory Methods
    def _read_memory_info(self) -> Tuple[float, float]:
        """Read memory used and total in bytes."""
        meminfo = Path("/proc/meminfo")
        if meminfo.exists():
            total = available = None
            try:
                for line in meminfo.read_text().splitlines():
                    if line.startswith("MemTotal:"):
                        total = int(line.split()[1]) * 1024  # kB to bytes
                    elif line.startswith("MemAvailable:"):
                        available = int(line.split()[1]) * 1024
                    if total and available:
                        used = total - available
                        return float(used), float(total)
            except (OSError, ValueError):
                pass

        # Fallback using sysconf
        if hasattr(os, "sysconf"):
            try:
                page_size = os.sysconf("SC_PAGE_SIZE")
                total_pages = os.sysconf("SC_PHYS_PAGES")
                avail_pages = os.sysconf("SC_AVPHYS_PAGES")
                total = page_size * total_pages
                available = page_size * avail_pages
                return float(total - available), float(total)
            except (ValueError, OSError):
                pass

        return 0.0, 1.0

    def _read_memory_percent(self) -> float:
        """Read memory usage percentage."""
        used, total = self._read_memory_info()
        return (used / total) * 100.0 if total > 0 else 0.0

    def _read_memory_used_gb(self) -> float:
        """Read used memory in GB."""
        used, _ = self._read_memory_info()
        return used / (1024**3)

    def _read_memory_total_gb(self) -> float:
        """Read total memory in GB."""
        _, total = self._read_memory_info()
        return total / (1024**3)

    # Disk Methods
    def _read_disk_info(self, path: str = "/") -> Tuple[float, float, float]:
        """Read disk used, free, total in bytes."""
        try:
            usage = shutil.disk_usage(path)
            return float(usage.used), float(usage.free), float(usage.total)
        except OSError:
            return 0.0, 0.0, 1.0

    def _read_disk_percent(self) -> float:
        """Read disk usage percentage."""
        used, _, total = self._read_disk_info()
        return (used / total) * 100.0 if total > 0 else 0.0

    def _read_disk_used_gb(self) -> float:
        """Read used disk space in GB."""
        used, _, _ = self._read_disk_info()
        return used / (1024**3)

    def _read_disk_total_gb(self) -> float:
        """Read total disk space in GB."""
        _, _, total = self._read_disk_info()
        return total / (1024**3)

    # Battery Methods
    def _read_battery_percent(self) -> Optional[int]:
        """Read battery percentage."""
        if self._platform == "Darwin":
            return self._read_macos_battery()
        elif self._platform == "Linux":
            return self._read_linux_battery()
        return None

    def _read_linux_battery(self) -> Optional[int]:
        """Read battery on Linux."""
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

    def _read_macos_battery(self) -> Optional[int]:
        """Read battery on macOS."""
        try:
            result = subprocess.run(
                ["pmset", "-g", "batt"],
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )
            match = re.search(r"(\d+)%", result.stdout)
            if match:
                return int(match.group(1))
        except (OSError, subprocess.TimeoutExpired):
            pass
        return None

    def _read_battery_charging(self) -> bool:
        """Check if battery is charging."""
        if self._platform == "Darwin":
            try:
                result = subprocess.run(
                    ["pmset", "-g", "batt"],
                    capture_output=True,
                    text=True,
                    timeout=2,
                    check=False,
                )
                return (
                    "AC Power" in result.stdout or "charging" in result.stdout.lower()
                )
            except (OSError, subprocess.TimeoutExpired):
                pass
        elif self._platform == "Linux":
            status_path = Path("/sys/class/power_supply/BAT0/status")
            if status_path.exists():
                try:
                    status = status_path.read_text().strip().lower()
                    return status in ("charging", "full")
                except OSError:
                    pass
        return False

    def _read_battery_info(self) -> Tuple[Optional[int], bool]:
        """Read battery percent and charging status in a single operation.

        Consolidates battery reading to avoid duplicate subprocess calls.

        Returns:
            Tuple of (battery_percent, is_charging)
        """
        if self._platform == "Darwin":
            return self._read_macos_battery_info()
        elif self._platform == "Linux":
            return self._read_linux_battery_info()
        return None, False

    def _read_macos_battery_info(self) -> Tuple[Optional[int], bool]:
        """Read battery info on macOS with a single pmset call."""
        try:
            result = subprocess.run(
                ["pmset", "-g", "batt"],
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )
            output = result.stdout

            # Extract battery percentage
            percent: Optional[int] = None
            match = re.search(r"(\d+)%", output)
            if match:
                percent = int(match.group(1))

            # Check if charging (AC Power or explicitly charging)
            is_charging = "AC Power" in output or "charging" in output.lower()

            return percent, is_charging
        except (OSError, subprocess.TimeoutExpired):
            return None, False

    def _read_linux_battery_info(self) -> Tuple[Optional[int], bool]:
        """Read battery info on Linux from sysfs."""
        power_path = Path("/sys/class/power_supply")
        if not power_path.exists():
            return None, False

        percent: Optional[int] = None
        is_charging = False

        # Find first BAT* device
        for bat_dir in sorted(power_path.glob("BAT*")):
            # Read capacity
            capacity_path = bat_dir / "capacity"
            if capacity_path.exists():
                try:
                    value = capacity_path.read_text().strip()
                    if value.isdigit():
                        percent = int(value)
                except OSError:
                    pass

            # Read charging status
            status_path = bat_dir / "status"
            if status_path.exists():
                try:
                    status = status_path.read_text().strip().lower()
                    is_charging = status in ("charging", "full")
                except OSError:
                    pass

            # Found a battery, return its info
            if percent is not None:
                return percent, is_charging

        return None, False

    # Network Methods
    def _read_network_bytes(self) -> Tuple[int, int]:
        """Read total network bytes received and sent."""
        recv_total = sent_total = 0

        # Linux
        net_dev = Path("/proc/net/dev")
        if net_dev.exists():
            try:
                for line in net_dev.read_text().splitlines()[2:]:
                    parts = line.split()
                    if len(parts) >= 10:
                        iface = parts[0].rstrip(":")
                        if iface not in ("lo", "docker0") and not iface.startswith(
                            "veth"
                        ):
                            recv_total += int(parts[1])
                            sent_total += int(parts[9])
            except (OSError, ValueError):
                pass
            return recv_total, sent_total

        # macOS using netstat
        if self._platform == "Darwin":
            try:
                result = subprocess.run(
                    ["netstat", "-ib"],
                    capture_output=True,
                    text=True,
                    timeout=2,
                    check=False,
                )
                for line in result.stdout.splitlines()[1:]:
                    parts = line.split()
                    if len(parts) >= 10:
                        iface = parts[0]
                        if iface.startswith(("en", "utun")):
                            try:
                                recv_total += int(parts[6])
                                sent_total += int(parts[9])
                            except (ValueError, IndexError):
                                continue
            except (OSError, subprocess.TimeoutExpired):
                pass

        return recv_total, sent_total

    def _calculate_download_speed(
        self, current_recv: int, current_time: float
    ) -> float:
        """Calculate download speed in MB/s.

        Args:
            current_recv: Current bytes received (pre-read)
            current_time: Current timestamp
        """
        elapsed = current_time - self._last_net_time
        if elapsed <= 0:
            return 0.0

        bytes_diff = current_recv - self._last_net_bytes_recv
        speed_mbps = (bytes_diff / elapsed) / (1024 * 1024)

        return max(0.0, speed_mbps)

    def _calculate_upload_speed(self, current_sent: int, current_time: float) -> float:
        """Calculate upload speed in MB/s.

        Args:
            current_sent: Current bytes sent (pre-read)
            current_time: Current timestamp
        """
        elapsed = current_time - self._last_net_time
        if elapsed <= 0:
            return 0.0

        bytes_diff = current_sent - self._last_net_bytes_sent
        speed_mbps = (bytes_diff / elapsed) / (1024 * 1024)

        return max(0.0, speed_mbps)

    def _check_network_connected(self) -> bool:
        """Check if network is connected."""
        # Simple check: try to read network interfaces
        recv, sent = self._read_network_bytes()
        return (recv + sent) > 0

    # Device Info
    def _read_device_model(self) -> str:
        """Read device model name (cached after first read)."""
        # Return cached value if available (device model doesn't change)
        if self._cached_device_model is not None:
            return self._cached_device_model

        # Linux device tree
        model_path = Path("/proc/device-tree/model")
        if model_path.exists():
            try:
                model = model_path.read_text().strip("\x00").strip()
                if model:
                    self._cached_device_model = model
                    return model
            except OSError:
                pass

        # macOS
        if self._platform == "Darwin":
            try:
                result = subprocess.run(
                    ["sysctl", "-n", "hw.model"],
                    capture_output=True,
                    text=True,
                    timeout=2,
                    check=False,
                )
                model = result.stdout.strip()
                if model:
                    self._cached_device_model = model
                    return model
            except (OSError, subprocess.TimeoutExpired):
                pass

        # Fallback
        fallback = platform.machine() or self._platform
        self._cached_device_model = fallback
        return fallback

    def cleanup(self) -> None:
        """Clean up resources."""
        self.stop()
        self._timer.deleteLater()
