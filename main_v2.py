#!/usr/bin/env python3
"""Entry point for the ULGEN v2.1 UI.

This launches the new professional UI with:
- Dashboard, Vehicle, Drone, and Settings pages
- Sidebar navigation
- System info navbar (hidden on Dashboard)
- Real-time system metrics monitoring
- Light/Dark/System theme support
"""

import sys
from pathlib import Path

# Add src to path for module resolution
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# OpenCV fallback for systems without cv2 installed
try:
    import cv2  # noqa: F401
except ImportError:

    class MockCV2:
        """Mock OpenCV module for when cv2 is not installed."""

        def __init__(self):
            self.CAP_PROP_FRAME_WIDTH = 3
            self.CAP_PROP_FRAME_HEIGHT = 4
            self.COLOR_BGR2RGB = 4

        class VideoCapture:
            """Mock video capture class."""

            def __init__(self, source=0):
                self.source = source

            def isOpened(self):
                return False

            def read(self):
                return False, None

            def release(self):
                pass

            def set(self, prop, value):
                pass

            def get(self, prop):
                return 0

        def cvtColor(self, img, code):
            return img

    sys.modules["cv2"] = MockCV2()

from ulgen.core.application_v2 import main

if __name__ == "__main__":
    sys.exit(main())
