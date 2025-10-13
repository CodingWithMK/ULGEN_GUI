# 🚁 ÜLGEN - AI-Driven Exploration Dashboard

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![PySide6](https://img.shields.io/badge/PySide6-6.7%2B-green.svg)](https://wiki.qt.io/Qt_for_Python)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)](#)
[![Architecture](https://img.shields.io/badge/Architecture-Modular-orange.svg)](#system-architecture)

## 📋 Table of Contents
- [Overview](#-overview)
- [Features](#-features)
- [System Architecture](#️-system-architecture)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Project Structure](#-project-structure)
- [Development](#️-development)
- [Contributing](#-contributing)
- [License](#️-license)

## 🎯 Overview

**ÜLGEN** is a professional-grade, modular GUI dashboard designed for drone telemetry monitoring, real-time video streaming, and AI-powered image analysis. Built from the ground up with modern software engineering practices, it provides a robust, maintainable, and extensible platform for drone control systems.

The application has been completely refactored from a monolithic 1400+ line script into a clean, modular architecture following SOLID principles and Python best practices.

### Key Highlights
- �️ **Modular Architecture**: Clean separation of concerns with dedicated packages
- 🎨 **Platform-Aware Theming**: Automatic light/dark theme detection with manual override
- 📊 **Real-time Telemetry**: Live flight data with professional instruments
- 📹 **Video Integration**: Multi-camera support with OpenCV backend
- 🔧 **Type Safety**: Comprehensive type hints and data validation
- 🚀 **Production Ready**: Professional error handling and resource management

## ✨ Features

### 🎨 **Modern User Interface**
- **Responsive Design**: 14-column grid system with adaptive layouts
- **Theme System**: Light/Dark/System themes with platform-specific styling
- **Navigation**: Sidebar navigation with smooth page transitions
- **Professional Cards**: Modular card-based layout system

### 📊 **Flight Telemetry & Instruments**
- **Live Data Streams**: Real-time telemetry updates (500ms intervals)
- **Flight Instruments**: Artificial horizon and climb rate indicators
- **LCD Displays**: Altitude, speed, battery, and signal strength monitoring
- **Progress Indicators**: Visual battery and signal strength bars

### 📹 **Video Processing**
- **Multi-Camera Support**: Vehicle and drone camera switching
- **Real-time Display**: 30fps video feed with OpenCV backend
- **Graceful Fallback**: Automatic fallback when OpenCV is unavailable
- **Resource Management**: Proper cleanup and memory management

### 🎛️ **Control Systems**
- **Drone Controls**: Takeoff, landing, and navigation commands
- **Image Analysis**: Upload, CNN processing, and analysis tools
- **Settings Management**: Persistent configuration and preferences
- **Status Monitoring**: Real-time system status and issue detection

## 🏗️ System Architecture

The ÜLGEN application follows a clean, modular architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                      │
├─────────────────────────────────────────────────────────────┤
│  Main Page          │  Drone Page        │  Navigation      │
│  - Dashboard        │  - Telemetry       │  - Sidebar       │
│  - Video Feed       │  - Instruments     │  - Theme Menu    │
│  - Analysis Tools   │  - Controls        │  - Page Router   │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                     COMPONENT LAYER                         │
├─────────────────────────────────────────────────────────────┤
│  Cards              │  Widgets           │  Instruments     │
│  - ResponsiveCard   │  - VideoFeed       │  - ArtificialHorizon │
│  - VideoCard        │  - StatusDisplay   │  - ClimbIndicator    │
│  - DataCard         │  - ProgressBar     │  - LCDNumber     │
└─────────────────────────────────────────────────────────────┘
                                │
┌─────────────────────────────────────────────────────────────┐
│                      SERVICE LAYER                          │
├─────────────────────────────────────────────────────────────┤
│  Core Services      │  Models            │  Utilities       │
│  - ThemeManager     │  - TelemetryData   │  - PlatformDetector │
│  - TelemetryService │  - ColorScheme     │  - ErrorHandling    │
│  - ApplicationCore  │  - MockGenerator   │  - ResourceManager │
└─────────────────────────────────────────────────────────────┘
```

### Architecture Principles
- **Dependency Injection**: Services injected into components
- **Observer Pattern**: Theme and telemetry updates via Qt signals
- **Factory Pattern**: Widget and component creation
- **Singleton Pattern**: Theme and platform managers
- **Command Pattern**: User actions and navigation
- **QML Ready** - Prepared for future declarative UI components

## 🚀 Quick Start

### Prerequisites
- Python 3.11 or higher
- macOS, Windows, or Linux
- Optional: Camera for video feed functionality

### Run the Application
```bash
# Clone the repository
git clone https://github.com/CodingWithMK/ULGEN_GUI.git
cd ULGEN_GUI

# Run directly with system Python (macOS/Linux)
python3 main.py

# Or on Windows
python main.py
```

The application will launch with:
- ✅ Main dashboard with video feed and analysis tools
- ✅ Sidebar navigation with theme switching
- ✅ Real-time telemetry simulation
- ✅ Responsive design adapting to window size

## 📦 Installation

### Option 1: System Python (Recommended for macOS)
```bash
# No installation needed - runs directly
python3 main.py
```

### Option 2: Virtual Environment
```bash
# Create virtual environment
python3 -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate

# Install dependencies
pip install PySide6 pydantic

# Optional: Install OpenCV for video functionality
pip install opencv-python

# Run application
python main.py
```

### Dependencies
- **PySide6**: Qt6 framework for Python GUI development
- **Pydantic**: Data validation and settings management (for telemetry models)
- **OpenCV** (optional): Video capture and processing
- **Python Standard Library**: pathlib, sys, typing, dataclasses

## 📁 Project Structure

```
ULGEN_GUI/
├── main.py                           # Application entry point
├── README.md                         # Project documentation
├── .gitignore                        # Git ignore patterns
│
├── src/ulgen/                        # Main application package
│   ├── __init__.py                   # Package initialization
│   │
│   ├── core/                         # Core application services
│   │   ├── __init__.py
│   │   ├── application.py            # Main application orchestrator
│   │   └── theme.py                  # Theme management system
│   │
│   ├── models/                       # Data models and business logic
│   │   ├── __init__.py
│   │   └── telemetry.py              # Telemetry data models and mock generator
│   │
│   ├── ui/                           # User interface components
│   │   ├── __init__.py
│   │   ├── navigation.py             # Sidebar navigation
│   │   │
│   │   ├── components/               # Reusable UI components
│   │   │   ├── __init__.py
│   │   │   └── cards.py              # Card system (ResponsiveCard, VideoCard, etc.)
│   │   │
│   │   ├── pages/                    # Application pages
│   │   │   ├── __init__.py
│   │   │   ├── main_page.py          # Main dashboard page
│   │   │   └── drone_page.py         # Drone telemetry page
│   │   │
│   │   └── widgets/                  # Custom widgets
│   │       ├── __init__.py
│   │       ├── video_feed.py         # Video feed widget with camera switching
│   │       └── instruments.py        # Flight instruments (horizon, climb rate)
│   │
│   └── utils/                        # Utilities and platform detection
│       ├── __init__.py
│       └── platform.py               # Platform-specific configuration
│
├── docs/                             # Project documentation
│   ├── 01_PRODUCT_REQUIREMENTS.md   # Product requirements document
│   ├── 02_ARCHITECTURE_DESIGN.md    # Architecture design document
│   └── ...                          # Additional documentation
│
└── env/                              # Virtual environment (optional)
```

### Key Components

#### 🏛️ **Core Layer (`src/ulgen/core/`)**
- **`application.py`**: Main application class with window management, page navigation, and service coordination
- **`theme.py`**: Platform-aware theme system with light/dark/system modes and persistent settings

#### 📊 **Models Layer (`src/ulgen/models/`)**
- **`telemetry.py`**: Telemetry data structures, mock data generation, and real-time update service

#### 🎨 **UI Layer (`src/ulgen/ui/`)**
- **`navigation.py`**: Sidebar with icon buttons, theme menu, and page routing
- **`pages/`**: Complete page implementations (main dashboard, drone telemetry)
- **`components/`**: Reusable card system for consistent layouts
- **`widgets/`**: Custom widgets (video feed, flight instruments)

#### 🔧 **Utils Layer (`src/ulgen/utils/`)**
- **`platform.py`**: Platform detection and OS-specific configuration

## 🛠️ Development

### Code Organization
The application follows these principles:
- **Single Responsibility**: Each module has a clear, focused purpose
- **Dependency Injection**: Services are injected rather than instantiated
- **Interface Segregation**: Small, focused interfaces rather than large monoliths
- **Open/Closed Principle**: Open for extension, closed for modification

### Adding New Features

#### Adding a New Page
1. Create page class in `src/ulgen/ui/pages/new_page.py`
2. Inherit from `QWidget` and accept theme/platform managers
3. Add page to stacked widget in `application.py`
4. Add navigation button in `navigation.py`

#### Adding a New Widget
1. Create widget in `src/ulgen/ui/widgets/new_widget.py`
2. Implement theme-aware styling via signals
3. Add proper resource cleanup in closeEvent
4. Use the widget in appropriate pages

#### Adding a New Service
1. Create service in appropriate package (core/models/utils)
2. Implement initialization in `application.py`
3. Connect service signals to UI components
4. Add proper cleanup in application closeEvent

### Testing
```bash
# Run basic functionality test
python3 main.py

# Test theme switching: Click 🎨 button in sidebar
# Test navigation: Click 🛸 button to switch to drone page
# Test video feed: Check camera dropdown functionality
```

### Code Style
- **Type Hints**: All functions use comprehensive type hints
- **Docstrings**: Google-style docstrings for all classes and methods
- **Error Handling**: Graceful error handling with proper exception types
- **Resource Management**: Proper cleanup of Qt objects and OpenCV resources

## 🤝 Contributing

1. **Fork the Repository**
   ```bash
   git fork https://github.com/CodingWithMK/ULGEN_GUI.git
   ```

2. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Follow Code Standards**
   - Use type hints for all functions
   - Add docstrings for classes and methods
   - Follow existing architecture patterns
   - Test your changes thoroughly

4. **Commit and Push**
   ```bash
   git commit -m "feat: add your feature description"
   git push origin feature/your-feature-name
   ```

5. **Open Pull Request**
   - Describe your changes clearly
   - Include screenshots if UI changes
   - Reference any related issues

### Development Guidelines
- **Architecture**: Follow the existing modular structure
- **Dependencies**: Minimize external dependencies
- **Performance**: Consider resource usage and cleanup
- **Cross-Platform**: Ensure compatibility across macOS, Windows, Linux

## ⚖️ License

This project is released under the **MIT License**. See [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- **Qt for Python Team**: For the excellent PySide6 framework
- **OpenCV Community**: For comprehensive computer vision capabilities  
- **Python Community**: For the robust ecosystem and tools
- **Original ULGEN Team**: For the initial concept and design inspiration

---

<div align="center">
<strong>Built with ❤️ for drone enthusiasts and developers</strong><br>
<sub>ÜLGEN Dashboard - Professional Drone Telemetry Interface</sub>
</div>
- Icons courtesy of [Font Awesome](https://fontawesome.com/) and [EmojiOne](https://www.emojione.com/).  
- Flight instrument gauge visuals adapted from open-source aviation gauge designs under creative commons licenses.  
- Thanks to all project contributors and the open-source community for feedback, bug reports, and pull requests.  
- This project would not be possible without the support of our internal engineering team and research collaborators.  

---
