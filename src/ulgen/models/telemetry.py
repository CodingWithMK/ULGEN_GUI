"""Telemetry data models and mock data generation.

This module provides the data structures and services for telemetry data
management, including realistic mock data generation for testing and development.

Extracted from the original UlgenDashboard telemetry update logic to maintain
100% functional compatibility.
"""

import random
import math
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, List, Optional, Any
from PySide6.QtCore import QObject, QTimer, Signal


@dataclass(frozen=True)
class TelemetryData:
    """Immutable telemetry data structure.

    Contains all telemetry values as they appear in the original application's
    update_telemetry() method and flight instrument calculations.
    """

    # Flight data (from original altitude_lcd, speed_lcd)
    altitude: float  # meters (20-150 range in original)
    speed: float  # km/s (0-45 range in original)

    # System status (from original battery_progress, signal_progress)
    battery_level: int  # percentage (60-100 range in original)
    signal_strength: int  # percentage (70-100 range in original)

    # Flight attitude (from original ArtificialHorizon)
    roll: float  # degrees (-30 to 30 range in original)
    pitch: float  # degrees (-15 to 15 range in original)
    yaw: float  # degrees (-180 to 180 range)

    # Navigation data
    heading: float  # degrees (0 to 360 compass heading)

    # Climb data (from original ClimbIndicator)
    climb_rate: float  # ft/min (-800 to 800 range in original)

    # Timestamp
    timestamp: datetime

    @classmethod
    def create_initial(cls) -> "TelemetryData":
        """Create initial telemetry data with safe default values."""
        return cls(
            altitude=50.0,
            speed=0.0,
            battery_level=80,
            signal_strength=90,
            roll=0.0,
            pitch=0.0,
            yaw=0.0,
            heading=0.0,
            climb_rate=0.0,
            timestamp=datetime.now(),
        )


class MockDataGenerator:
    """Generates realistic mock telemetry data with smooth transitions.

    This class replicates the random data generation logic from the original
    application's update_telemetry() method and instrument update methods.
    """

    def __init__(self) -> None:
        """Initialize mock data generator with starting values."""
        self.current_data = TelemetryData.create_initial()

    def generate_next_frame(self) -> TelemetryData:
        """Generate next telemetry frame with realistic changes.

        This method replicates the exact random value generation logic from:
        - update_telemetry() for altitude, speed, battery, signal
        - ArtificialHorizon.update_values() for roll, pitch
        - ClimbIndicator.update_values() for climb_rate

        Returns:
            New TelemetryData with updated values
        """
        # Flight data - matches original update_telemetry() logic exactly
        altitude = random.uniform(20, 150)  # Original range: 20-150
        speed = random.uniform(0, 45)  # Original range: 0-45

        # System status - matches original ranges
        battery = random.randint(60, 100)  # Original range: 60-100
        signal = random.randint(70, 100)  # Original range: 70-100

        # Flight attitude - matches ArtificialHorizon.update_values() exactly
        # Original: self.roll += random.uniform(-1, 1), limited to -30/+30
        new_roll = self.current_data.roll + random.uniform(-1, 1)
        roll = max(min(new_roll, 30), -30)

        # Original: self.pitch += random.uniform(-0.5, 0.5), limited to -15/+15
        new_pitch = self.current_data.pitch + random.uniform(-0.5, 0.5)
        pitch = max(min(new_pitch, 15), -15)

        # Yaw - smooth incremental changes, wraps at -180/+180
        new_yaw = self.current_data.yaw + random.uniform(-2, 2)
        if new_yaw > 180:
            new_yaw -= 360
        elif new_yaw < -180:
            new_yaw += 360
        yaw = new_yaw

        # Heading - compass heading 0-360 degrees, smooth changes
        new_heading = self.current_data.heading + random.uniform(-3, 3)
        if new_heading >= 360:
            new_heading -= 360
        elif new_heading < 0:
            new_heading += 360
        heading = new_heading

        # Climb rate - matches ClimbIndicator.update_values() exactly
        climb_rate = random.uniform(-800, 800)  # Original range: -800 to +800

        # Create new data frame
        new_data = TelemetryData(
            altitude=altitude,
            speed=speed,
            battery_level=battery,
            signal_strength=signal,
            roll=roll,
            pitch=pitch,
            yaw=yaw,
            heading=heading,
            climb_rate=climb_rate,
            timestamp=datetime.now(),
        )

        self.current_data = new_data
        return new_data


class TelemetryService(QObject):
    """Telemetry data management service with observer pattern.

    This service manages telemetry data updates and provides an observer pattern
    for components that need to react to telemetry changes. It replicates the
    timer-based update system from the original application.
    """

    # Signals - matches original timer-based update pattern
    data_updated = Signal(TelemetryData)  # Emitted on each data update
    service_started = Signal()  # Emitted when service starts
    service_stopped = Signal()  # Emitted when service stops

    def __init__(self) -> None:
        """Initialize telemetry service."""
        super().__init__()

        self.data_generator = MockDataGenerator()
        self.current_data = self.data_generator.current_data
        self.observers: List[Callable[[TelemetryData], None]] = []

        # Timer setup - matches original timer intervals
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self._generate_and_emit_data)

        self.is_running = False

    def start_updates(self, interval_ms: int = 500) -> None:
        """Start periodic telemetry updates.

        Args:
            interval_ms: Update interval in milliseconds (default 500ms matches original)
        """
        if not self.is_running:
            self.update_timer.start(interval_ms)
            self.is_running = True
            self.service_started.emit()

    def stop_updates(self) -> None:
        """Stop telemetry updates."""
        if self.is_running:
            self.update_timer.stop()
            self.is_running = False
            self.service_stopped.emit()

    def get_current_data(self) -> TelemetryData:
        """Get current telemetry data snapshot."""
        return self.current_data

    def add_observer(self, callback: Callable[[TelemetryData], None]) -> None:
        """Add telemetry data observer.

        Args:
            callback: Function to call with new telemetry data
        """
        if callback not in self.observers:
            self.observers.append(callback)

    def remove_observer(self, callback: Callable[[TelemetryData], None]) -> None:
        """Remove telemetry data observer.

        Args:
            callback: Function to remove from observers
        """
        if callback in self.observers:
            self.observers.remove(callback)

    def _generate_and_emit_data(self) -> None:
        """Generate new telemetry data and notify all observers."""
        # Generate new data frame
        self.current_data = self.data_generator.generate_next_frame()

        # Emit Qt signal
        self.data_updated.emit(self.current_data)

        # Notify observers (for non-Qt components)
        for observer in self.observers:
            try:
                observer(self.current_data)
            except Exception as e:
                # Log error but don't stop service
                print(f"Error in telemetry observer: {e}")

    def cleanup(self) -> None:
        """Clean up telemetry service resources."""
        self.stop_updates()
        self.observers.clear()

        # Cleanup timer
        if self.update_timer:
            self.update_timer.stop()
            self.update_timer.deleteLater()
