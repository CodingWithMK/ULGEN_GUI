#!/usr/bin/env python3
"""Entry point for the ULGEN v2 UI (keeps old UI intact)."""

import sys
from pathlib import Path

src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Keep same OpenCV fallback behavior as main.py
try:
    import cv2  # noqa: F401
except ImportError:
    class MockCV2:
        def __init__(self):
            self.CAP_PROP_FRAME_WIDTH = 3
            self.CAP_PROP_FRAME_HEIGHT = 4
            self.COLOR_BGR2RGB = 4

        class VideoCapture:
            def __init__(self, source=0):
                self.source = source

            def isOpened(self):
                return False

            def read(self):
                return False, None

            def release(self):
                pass

        def cvtColor(self, img, code):
            return img

    sys.modules["cv2"] = MockCV2()

from ulgen.core.application_v2 import main

if __name__ == "__main__":
    sys.exit(main())
