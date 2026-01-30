# ÜLGEN – New UI Redesign (Vehicle / Drone / Settings)

This file is a step-by-step implementation plan only (no UI changes performed yet).

## Wireframe notes (from `assets/Gemini_Generated_Image_e95l9e95l9e95l9e.png`)
- The wireframe is a single wide image that visually shows **three separate screens side-by-side** (matching its ~3:1 aspect ratio).
- The screens are described as: **Vehicle**, **Drone**, and **Settings**.
- Assumption for implementation: “window” means a **page/view inside the existing main window** (using the current `QStackedWidget`), not three separate OS-level windows. If you truly want separate top-level windows, we can adapt the plan (see “Variant B” below).

## Current UI architecture (what exists today)
- Main window orchestrator: `UlgenApplication` in [src/ulgen/core/application.py](src/ulgen/core/application.py)
- Navigation: fixed 80px sidebar emitting page indices in [src/ulgen/ui/navigation.py](src/ulgen/ui/navigation.py)
- Pages (stacked):
  - Dashboard/main: [src/ulgen/ui/pages/main_page.py](src/ulgen/ui/pages/main_page.py)
  - Drone telemetry: [src/ulgen/ui/pages/drone_page.py](src/ulgen/ui/pages/drone_page.py)
- Reusable building blocks:
  - Cards: [src/ulgen/ui/components/cards.py](src/ulgen/ui/components/cards.py)
  - Video: [src/ulgen/ui/widgets/video_feed.py](src/ulgen/ui/widgets/video_feed.py)
  - Instruments: [src/ulgen/ui/widgets/instruments.py](src/ulgen/ui/widgets/instruments.py)
- Services:
  - Theme: `ThemeManager` in [src/ulgen/core/theme.py](src/ulgen/core/theme.py)
  - Telemetry: `TelemetryService` in [src/ulgen/models/telemetry.py](src/ulgen/models/telemetry.py)

---

## Implementation plan (Variant A: 3 pages inside the existing main window)

### Phase 0 — Clarify mapping (fast, prevents rework)
- [ ] List every visible section in each wireframe screen (Vehicle/Drone/Settings): headers, side panels, cards, tables, buttons, status chips.
- [ ] Decide what is shared across screens (common header/status bar, common left nav, common spacing/grid rules).
- [ ] Decide minimum viable first delivery:
  - [ ] Vehicle page skeleton (layout only)
  - [ ] Drone page skeleton (layout only)
  - [ ] Settings page skeleton (layout + persistence)

### Phase 1 — Navigation & routing (foundation)
- [ ] Define page indices & naming (recommended):
  - [ ] `0 = Vehicle`
  - [ ] `1 = Drone`
  - [ ] `2 = Settings`
- [ ] Update `NavigationSidebar` button semantics:
  - [ ] Pick icons & tooltips that match the wireframe (Vehicle/Drone/Settings)
  - [ ] Make each button emit the correct `page_requested` index
  - [ ] Keep existing theme menu + power button behavior intact
- [ ] Update `UlgenApplication` to register 3 pages in `QStackedWidget` and switch reliably.

### Phase 2 — Page scaffolds (structure first)
- [ ] Create new page modules:
  - [ ] Add `VehiclePage` in `src/ulgen/ui/pages/vehicle_page.py`
  - [ ] Add `SettingsPage` in `src/ulgen/ui/pages/settings_page.py`
- [ ] Decide what happens to today’s `MainPage`:
  - [ ] Option 1 (recommended): keep `MainPage` as-is temporarily, then migrate its content into `VehiclePage` incrementally
  - [ ] Option 2: rename/refactor `MainPage` into `VehiclePage` (bigger diff; do later)
- [ ] Keep page constructors consistent with existing DI pattern:
  - [ ] `VehiclePage(theme_manager, platform_detector, telemetry_service?, parent=None)`
  - [ ] `DronePage(theme_manager, platform_detector, telemetry_service, parent=None)` (already exists)
  - [ ] `SettingsPage(theme_manager, platform_detector, settings_service?, parent=None)`

### Phase 3 — Shared UI components (reduce duplication)
- [ ] Extract a reusable **Header/Topbar** component if the wireframe uses one across screens:
  - [ ] Title + subtitle
  - [ ] Status badges/indicators
  - [ ] Optional right-side actions
- [ ] Extract reusable “info box / status chip” widgets (currently embedded inside `MainPage._create_status_indicators`).
- [ ] Standardize spacing and card styles through helpers (still using theme colors from `ThemeManager`).

### Phase 4 — Implement Vehicle screen (wireframe → widgets)
- [ ] Map each Vehicle wireframe region to one of:
  - [ ] existing widgets (`VideoFeedWidget`, cards)
  - [ ] new small widgets (tables, lists, toggles)
  - [ ] telemetry-derived readouts (from `TelemetryService`)
- [ ] Implement layout first (placeholders), then wire data:
  - [ ] Layout skeleton (grids/rows/columns)
  - [ ] Visual styling parity (card radii, fonts, spacing)
  - [ ] Connect telemetry signals for live values
  - [ ] Ensure resize responsiveness (scroll area behavior consistent)

### Phase 5 — Implement Drone screen (align existing DronePage to wireframe)
- [ ] Compare wireframe Drone screen to current `DronePage`:
  - [ ] Identify elements that match (flight data, video, instruments)
  - [ ] Identify missing/new elements (extra controls, different grouping)
- [ ] Refactor `DronePage` layout to match wireframe while preserving:
  - [ ] telemetry updates
  - [ ] video cleanup logic
  - [ ] theme responsiveness

### Phase 6 — Implement Settings screen (most important for persistence)
- [ ] Decide settings storage mechanism:
  - [ ] Option A: Qt `QSettings` (native, simplest)
  - [ ] Option B: JSON config file under user home/app dir
  - [ ] Option C: Pydantic model + JSON (strong validation)
- [ ] Create a settings service API (thin wrapper):
  - [ ] `get(key, default)` / `set(key, value)`
  - [ ] signals for `settings_changed`
- [ ] Implement Settings UI elements from wireframe (placeholders → working):
  - [ ] Theme selection (must remain compatible with `ThemeManager`)
  - [ ] Video device selection (if in wireframe)
  - [ ] Telemetry simulation toggles / refresh interval (if desired)
  - [ ] Save/apply/reset flows

### Phase 7 — Integration & polish
- [ ] Ensure theme changes propagate to all pages (already via `ThemeManager.theme_changed`).
- [ ] Confirm page switching doesn’t leak camera resources:
  - [ ] stop/restart feeds as needed
  - [ ] cleanup on close remains correct
- [ ] Add keyboard shortcuts (optional):
  - [ ] `Ctrl+1/2/3` to switch pages
- [ ] Validate on macOS / Windows / Linux if possible (fonts, border radius, scrollbars).

### Phase 8 — Verification checklist (manual)
- [ ] Navigation: Vehicle/Drone/Settings buttons switch correctly.
- [ ] Theme: light/dark/system changes update all screens and menus.
- [ ] Drone telemetry: values update; instruments render; no exceptions.
- [ ] Video: camera switching works; resources clean up on exit.
- [ ] Settings persistence: restart app and confirm settings are retained.

---

## Variant B (if you truly want 3 separate top-level windows)
- [ ] Decide window ownership model:
  - [ ] single `QApplication` with 3 `QMainWindow`s
  - [ ] a controller that opens/closes windows and shares services (Theme/Telemetry)
- [ ] Replace `QStackedWidget` navigation with window-show/hide actions.
- [ ] Ensure shared services are singletons or injected from a shared “app core” object.
- [ ] Update close behavior: closing one window shouldn’t necessarily quit the whole app unless intended.

---

## Suggested delivery milestones
- [ ] Milestone 1: Navigation updated + 3 placeholder pages (no feature loss).
- [ ] Milestone 2: Vehicle page matches wireframe layout (placeholders allowed).
- [ ] Milestone 3: Drone page matches wireframe + telemetry/video stable.
- [ ] Milestone 4: Settings page functional + persistent + theme integrated.
