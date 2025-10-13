#!/usr/bin/env python3
"""Entry point for the ULGEN GUI application.

This script initializes and runs the main ULGEN GUI application with proper
Python path configuration for modular imports. Works with system Python3 on macOS.
"""

import sys
import os
from pathlib import Path

# Add the src directory to Python path for imports
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Check if we can import cv2, if not create a mock
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    # Create a mock cv2 module for video functionality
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
    
    # Install mock cv2 in sys.modules
    sys.modules['cv2'] = MockCV2()

from ulgen.core.application import main

if __name__ == "__main__":
    sys.exit(main())