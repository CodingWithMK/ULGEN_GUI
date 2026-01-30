# ÜLGEN GUI v2 — Engineering Architecture Analysis

## Scope & Audience
- **Scope:** v2 UI only (entrypoint `main_v2.py` and `src/ulgen/ui_v2`).
- **Audience:** engineering/R&D teams evaluating extensibility, runtime flow, and integration points.
- **Out of scope:** legacy v1 UI implementation details.

## System Summary
The v2 UI is a PySide6 desktop application organized around a **sidebar-driven, stacked-page layout**. The core runtime manages shared services (theme, telemetry, settings, platform detection) and injects them into three primary pages: **Vehicle Overview**, **Drone Telemetry**, and **Settings**. Telemetry is currently mock-generated via timers; video feeds are driven by OpenCV with a 30ms update loop and a camera selector. Theme and settings persistence are handled via Qt `QSettings` and propagate through Qt signals.

### Key Runtime Services
- **`ThemeManager`** (`src/ulgen/core/theme.py`) — resolves system/light/dark theme, emits `theme_changed`.
- **`TelemetryService`** (`src/ulgen/models/telemetry.py`) — timer-driven mock telemetry, emits `data_updated`.
- **`SettingsService`** (`src/ulgen/services/settings_service.py`) — persists preferences, emits `settings_changed`.
- **`PlatformDetector`** (`src/ulgen/utils/platform.py`) — OS-specific font and radius selection.

## High-Level Architecture
```mermaid
flowchart LR
  subgraph Entry
    main_v2[main_v2.py]
  end
  subgraph Core
    AppV2[UlgenApplicationV2]
    Theme[ThemeManager]
    Platform[PlatformDetector]
    Telemetry[TelemetryService]
    Settings[SettingsService]
  end
  subgraph UI
    Sidebar[NavigationSidebarV2]
    Vehicle[VehiclePage]
    Drone[DronePageV2]
    SettingsPage[SettingsPage]
  end
  subgraph Shared
    Cards[ResponsiveCard + create_card_with_theme]
    Video[VideoFeedWidget]
    Instruments[ArtificialHorizon + ClimbIndicator]
  end

  main_v2 --> AppV2
  AppV2 --> Theme
  AppV2 --> Platform
  AppV2 --> Telemetry
  AppV2 --> Settings
  AppV2 --> Sidebar
  AppV2 --> Vehicle
  AppV2 --> Drone
  AppV2 --> SettingsPage

  Vehicle --> Cards
  Vehicle --> Video
  Drone --> Cards
  Drone --> Video
  Drone --> Instruments
  SettingsPage --> Cards
```

## Runtime Boot Flow
```mermaid
sequenceDiagram
  participant main as main_v2.py
  participant app as UlgenApplicationV2
  participant settings as SettingsService
  participant telemetry as TelemetryService
  participant ui as UI Stack

  main->>app: main()
  app->>settings: init + load defaults (QSettings)
  app->>telemetry: init + start_updates(interval)
  app->>ui: build sidebar + pages
  app->>app: apply platform theme
  app->>ui: apply stored video device
  app-->>main: event loop
```

## Module Inventory (v2-Relevant)
| Module | Responsibility | Notes |
| --- | --- | --- |
| `main_v2.py` | Entrypoint, sets `src` path, OpenCV fallback, runs v2 app | CV2 fallback stubs provided when OpenCV missing |
| `src/ulgen/core/application_v2.py` | Main window, service wiring, page routing | Starts telemetry, applies theme, manages video device |
| `src/ulgen/services/settings_service.py` | QSettings persistence | Emits `settings_changed`, holds defaults |
| `src/ulgen/core/theme.py` | Theme resolution + signal | Uses `QSettings("ULGEN", "Dashboard")` |
| `src/ulgen/models/telemetry.py` | Telemetry data + mock generator | 500ms default updates |
| `src/ulgen/ui_v2/navigation.py` | Sidebar + theme menu | Emits `page_requested`, `theme_change_requested` |
| `src/ulgen/ui_v2/pages/vehicle_page.py` | Vehicle overview UI | Video + telemetry summary + diagnostics + mission queue |
| `src/ulgen/ui_v2/pages/drone_page.py` | Drone UI | Flight data, instruments, controls, drone video |
| `src/ulgen/ui_v2/pages/settings_page.py` | Preferences UI | Theme, telemetry interval, video device, debug |
| `src/ulgen/ui/widgets/video_feed.py` | OpenCV video capture widget | 30ms timer, camera selector |
| `src/ulgen/ui/widgets/instruments.py` | Artificial horizon + climb rate | Updated via telemetry values |
| `src/ulgen/ui/components/cards.py` | Card layout system | Reused by v2 pages |
| `src/ulgen/utils/platform.py` | OS-specific UI styling | Font family + border radius |

## Navigation & Page Model
The v2 UI uses a **sidebar** with explicit page indices mapped into a `QStackedWidget`:
- **Index 0**: Vehicle overview
- **Index 1**: Drone telemetry
- **Index 2**: Settings

```mermaid
stateDiagram-v2
  [*] --> Vehicle
  Vehicle --> Drone: sidebar index 1
  Vehicle --> Settings: sidebar index 2
  Drone --> Vehicle: "Back to Vehicle"
  Drone --> Settings: sidebar index 2
  Settings --> Vehicle: sidebar index 0
  Settings --> Drone: sidebar index 1
```

## Page-Level Architecture

### VehiclePage
**Purpose:** System overview of vehicle state, live video, diagnostics, and mission queue.

**Layout** (`12-column grid`):
- **Video card (0,0 span 2x6):** `VideoFeedWidget` (live vehicle camera).
- **Telemetry card (0,6 span 1x3):** altitude, speed, battery, signal.
- **Diagnostics card (1,6 span 1x3):** static list of health items.
- **Mission queue (0,9 span 2x3):** static mission list.

**Telemetry binding:** subscribes to `TelemetryService.data_updated`.
- Updates altitude/speed labels and battery/signal progress bars.

### DronePageV2
**Purpose:** Flight instrumentation + control surface for drone operations.

**Layout:**
- **Flight data card:** LCDs for altitude/speed + progress bars.
- **Drone video card:** `VideoFeedWidget` (drone camera).
- **Instruments card:** `ArtificialHorizon`, `ClimbIndicator`.
- **Controls row:** back, takeoff, land buttons (signals emitted).

**Telemetry binding:** updates LCDs, progress bars, and instrument widgets.

### SettingsPage
**Purpose:** Persistent configuration management for v2 runtime behavior.

**UI structure:**
- Snapshot cards for current settings (theme, telemetry, video).
- Form for theme selection, telemetry interval, video device, debug flag.
- Apply & reset actions tied to `SettingsService`.

**Behavior:**
- `Apply` writes to `SettingsService` and updates `ThemeManager` immediately.
- `Reset` restores default values, re-applies settings.

## Telemetry Data Flow
Telemetry is mock-generated and emitted via Qt signals, feeding both vehicle and drone pages.

```mermaid
sequenceDiagram
  participant timer as QTimer (TelemetryService)
  participant service as TelemetryService
  participant vehicle as VehiclePage
  participant drone as DronePageV2

  timer->>service: timeout
  service->>service: generate_next_frame()
  service-->>vehicle: data_updated(TelemetryData)
  service-->>drone: data_updated(TelemetryData)
  vehicle->>vehicle: update labels/progress
  drone->>drone: update LCDs + instruments
```

**`TelemetryData` fields:**
- `altitude`, `speed` (float)
- `battery_level`, `signal_strength` (int)
- `roll`, `pitch` (float)
- `climb_rate` (float)
- `timestamp`

## Video Pipeline
Video widgets use OpenCV and a 30ms timer to read frames and update the UI.

```mermaid
sequenceDiagram
  participant widget as VideoFeedWidget
  participant cap as cv2.VideoCapture
  participant timer as QTimer

  widget->>cap: open camera (selected device)
  timer->>cap: read()
  cap-->>widget: frame
  widget->>widget: BGR->RGB + QImage
  widget->>widget: scale + setPixmap
```

**Notes:**
- `main_v2.py` installs a `MockCV2` when OpenCV is missing.
- Camera selection is persisted via `SettingsService` and applied on boot.

## Theme & Platform Adaptation
- `ThemeManager` resolves **light/dark/system** and emits `theme_changed`.
- `PlatformDetector` provides font family and border radius per OS.
- `UlgenApplicationV2._apply_platform_theme()` propagates global stylesheet updates.

```mermaid
sequenceDiagram
  participant sidebar as NavigationSidebarV2
  participant theme as ThemeManager
  participant app as UlgenApplicationV2
  participant page as Pages

  sidebar->>theme: set_theme(theme)
  theme-->>app: theme_changed(colors)
  app->>app: apply platform stylesheet
  app-->>page: pages listen + update card styles
```

## Settings & Persistence
`SettingsService` wraps `QSettings` and emits change notifications.

**Defaults:**
- `theme`: system
- `telemetry_interval_ms`: 500
- `video_device`: 0
- `show_debug`: false

```mermaid
sequenceDiagram
  participant settingsPage as SettingsPage
  participant settingsSvc as SettingsService
  participant app as UlgenApplicationV2
  participant telemetry as TelemetryService
  participant theme as ThemeManager

  settingsPage->>settingsSvc: set(key, value)
  settingsSvc-->>app: settings_changed(key, value)
  app->>telemetry: restart on interval change
  app->>app: apply video device change
  settingsPage->>theme: set_theme()
  theme-->>app: theme_changed(colors)
```

## Lifecycle & Resource Management
- Telemetry updates start on boot and stop on close.
- Video capture resources are released on application shutdown.
- QTimers are used for telemetry (500ms default) and video (30ms).

## Extension Points (R&D Focus)
- **Telemetry source swap:** replace `MockDataGenerator` with real flight data feed.
- **Mission queue:** connect list data to planner/mission service.
- **Diagnostics:** replace static list with health check engine + alerts.
- **Control actions:** wire takeoff/land buttons to flight controller commands.
- **Debug overlays:** leverage `show_debug` setting for rendering overlays in video/instruments.
- **Video device discovery:** replace static list with runtime device enumeration.

## Risks & Gaps
- **Mock telemetry only:** no interface abstraction for live telemetry providers.
- **Static diagnostics/mission lists:** UI placeholders not data-driven.
- **Settings theme storage split:** theme uses `QSettings("ULGEN", "Dashboard")` while v2 settings use `("ULGEN", "ULGEN_GUI_V2")`.
- **No test harness:** no automated tests around settings, telemetry, or UI behavior.

## Engineering Checklist (Quick Start)
- Run v2 UI: `python3 main_v2.py`
- Install dependencies: `pip install pyside6` (optional `opencv-python` for video)
- Default telemetry interval: 500ms
- Default video device: 0
