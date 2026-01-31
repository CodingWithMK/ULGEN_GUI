# ULGEN GUI v2.1 - UI Refinement PRD

## Product Requirements Document
**Version:** 2.1  
**Last Updated:** January 31, 2026  
**Status:** Completed

---

## 1. Overview

### 1.1 Purpose
This PRD outlines the UI refinement requirements for ULGEN GUI v2.1, focusing on creating a professional Industrial/Military aesthetic with improved readability and usability.

### 1.2 Background
ULGEN (ÜLGEN) is an AI-Driven Exploration Dashboard for drone and vehicle telemetry monitoring. The v2.1 update addresses user feedback requesting:
- More professional, industrial appearance
- Larger, more readable text and widgets
- Cleaner navigation with icon + text labels
- Removal of development roadmap from production UI

### 1.3 Goals
- Establish a cohesive Industrial/Military visual identity
- Improve readability across all components
- Enhance navigation clarity with descriptive labels
- Streamline settings page for end-user focus

---

## 2. Design System

### 2.1 Color Palette - Industrial/Military Dark Theme

| Element | Color Code | Description |
|---------|------------|-------------|
| Background | `#0D1117` | Very dark charcoal (primary background) |
| Card Background | `#161B22` | Slightly lighter for cards/panels |
| Card Border | `#30363D` | Subtle border definition |
| Primary Accent | `#F5A623` | Amber/Gold (industrial warning/accent) |
| Success | `#00C853` | Tactical green |
| Danger | `#FF5252` | Alert red |
| Warning | `#FFB300` | Caution amber |
| Text Primary | `#E6EDF3` | High contrast white |
| Text Secondary | `#8B949E` | Muted gray for labels |
| Highlight | `#00D4FF` | Cyan for special elements |

### 2.2 Typography Scale

| Component | Previous | Updated | Weight |
|-----------|----------|---------|--------|
| Page Title | 24px | 24px | 700 |
| Card Title (TitledCard) | 14px | 16px | 600 |
| Section Title | 14px | 16px | 600 |
| MetricCard Value | 18px | 24px | 700 |
| MetricCard Label | 9px | 11px | 600 |
| StatusCard Status | 13px | 15px | 600 |
| StatusCard Label | 11px | 12px | 500 |
| Body Text | 12px | 13-14px | 400 |
| Small Labels | 10px | 11px | 400 |

### 2.3 Spacing & Sizing

| Element | Previous | Updated |
|---------|----------|---------|
| Card Padding | 12-16px | 16-20px |
| Card Spacing | 12px | 14px |
| Sidebar Width | 72px | 200px |
| System Navbar Height | 40px | 48px |
| Metric Chip Min Height | auto | 36px |

---

## 3. Component Specifications

### 3.1 Sidebar Navigation

**Requirements:**
- Fixed width: 200px
- Icon + Text label for each navigation item
- Section headers for grouping (NAVIGATION, APPEARANCE)
- Project branding at bottom

**Navigation Items:**
| Icon | Label | Target Page |
|------|-------|-------------|
| ⊞ | Dashboard | Dashboard overview |
| ⬡ | Vehicle | Vehicle monitoring |
| ✈ | Drone | Drone telemetry |
| ⚙ | Settings | App configuration |

**Visual Styling:**
- Active state: Primary accent background with dark text
- Hover state: Subtle background highlight
- Inactive: Secondary text color

### 3.2 System Info Navbar

**Requirements:**
- Height: 48px (increased from 40px)
- Metric chips with 36px minimum height
- Larger font sizes for readability

**Displayed Metrics:**
- Device model name
- Battery percentage
- CPU usage
- Memory usage
- Disk usage
- Network download speed
- Network upload speed

**Font Sizes:**
| Element | Size |
|---------|------|
| Device Label | 14px |
| Chip Icon | 14px |
| Chip Value | 13px |
| Chip Label | 11px |

### 3.3 Card Components

#### MetricCard
- Value font: 24px bold
- Label font: 11px uppercase
- Unit font: 14px
- Padding: 16px horizontal, 14px vertical

#### StatusCard
- Status font: 15px semibold
- Label font: 12px
- Indicator: 8px circle
- Padding: 16px horizontal, 14px vertical

#### TitledCard
- Title font: 16px semibold
- Subtitle font: 12px
- Padding: 20px all sides

### 3.4 Flight Instruments (Drone Page)

| Instrument | Previous Size | Updated Size |
|------------|---------------|--------------|
| Artificial Horizon | 180x180px | 250x250px |
| Climb Indicator | 120x180px | 150x250px |
| Instruments Panel | 300x250px | 380x320px |

### 3.5 Sensor Gauges (Vehicle Page)

| Property | Previous | Updated |
|----------|----------|---------|
| Minimum Size | 120x140px | 150x175px |
| Value Font | 16pt | 20pt |
| Unit Font | 9pt | 11pt |
| Title Font | 10pt | 12pt |

---

## 4. Page-Specific Requirements

### 4.1 Dashboard Page

**Components:**
- Camera feed widget with source selector
- Quick status cards (Vehicle, Drone, YOLO Model)
- AI Assistant chat widget
- System status panel
- Telemetry summary panel

**Font Size Updates:**
| Element | Previous | Updated |
|---------|----------|---------|
| Camera Title | 13px | 15px |
| AI Title | 14px | 16px |
| Chat Text | 12px | 13px |
| System Labels | 11px | 13px |
| Telemetry Title | 14px | 16px |

### 4.2 Vehicle Page

**Components:**
- Vehicle camera feed
- Thermal camera feed
- Radar sensor gauges (Front/Rear)
- Vehicle metrics panel (Battery, Speed, Temp)
- Map widget

**Font Size Updates:**
| Element | Previous | Updated |
|---------|----------|---------|
| Metric Labels | 12px | 14px |
| Metric Values | 14px | 18px |

### 4.3 Drone Page

**Components:**
- Drone camera feed with REC/LIVE indicators
- Flight instruments panel (Artificial Horizon, Climb Indicator)
- Drone metrics panel (Battery, Speed, Altitude, Flight Time, Distance)
- Telemetry data panel (Roll, Pitch, Yaw, Heading, GPS, Signal)

**Font Size Updates:**
| Element | Previous | Updated |
|---------|----------|---------|
| Metric Labels | 11px | 13px |
| Metric Values | 16px | 20px |
| Data Labels | 12px | 14px |
| Data Values | 12px | 14px |

### 4.4 Settings Page

**Sections:**
1. **Appearance**
   - Theme selector (Light/Dark/System)
   - UI Scale slider (75-150%)

2. **AI Models**
   - YOLO Model selector (yolov8n through yolov8x)
   - Local LLM selector (Llama, Mistral, Phi, Gemma)

3. **About**
   - Application name and version
   - Brief description
   - Technology stack

**Removed:**
- Development Roadmap section (entire right column)
- All phase/milestone displays
- Checkbox items for completed/pending features

---

## 5. Implementation Summary

### 5.1 Files Modified

| File | Changes |
|------|---------|
| `src/ulgen/core/theme.py` | Industrial/military color palette |
| `src/ulgen/models/telemetry.py` | Added `yaw` and `heading` attributes |
| `src/ulgen/ui_v2/components/sidebar.py` | 200px width, icons + text labels |
| `src/ulgen/ui_v2/components/cards.py` | Increased font sizes and padding |
| `src/ulgen/ui_v2/components/system_navbar.py` | 48px height, larger chips |
| `src/ulgen/ui_v2/pages/dashboard_page.py` | Larger fonts throughout |
| `src/ulgen/ui_v2/pages/vehicle_page.py` | Larger gauges (150x175), bigger fonts |
| `src/ulgen/ui_v2/pages/drone_page.py` | Larger instruments (250x250), bigger fonts |
| `src/ulgen/ui_v2/pages/settings_page.py` | Removed RoadmapSection class |

### 5.2 Lines of Code Impact

| Change Type | Approximate Lines |
|-------------|-------------------|
| Added | ~50 |
| Modified | ~200 |
| Removed | ~220 (RoadmapSection) |
| Net Change | ~30 lines added |

---

## 6. Acceptance Criteria

### 6.1 Visual Requirements
- [x] Dark charcoal background (#0D1117) applied
- [x] Amber accent color (#F5A623) for primary actions
- [x] All text meets minimum size requirements
- [x] Sidebar displays icons with text labels
- [x] Flight instruments are 250x250px minimum

### 6.2 Functional Requirements
- [x] Theme switching works correctly
- [x] All telemetry data displays (including yaw/heading)
- [x] Navigation between pages functions properly
- [x] Settings page has no roadmap section

### 6.3 Code Quality
- [x] No syntax errors in modified files
- [x] Consistent styling patterns
- [x] Proper type hints maintained

---

## 7. Future Considerations

### 7.1 Potential Enhancements
- Custom icon font instead of Unicode symbols
- Theme color customization in settings
- Responsive layout for different screen sizes
- High contrast accessibility mode

### 7.2 Technical Debt
- LSP type checker warnings for QLayout.addLayout() calls
- Consider creating a dedicated ThemeColors class for better type safety

---

## 8. Appendix

### 8.1 Technology Stack
- **Framework:** PySide6 (Qt6)
- **Language:** Python 3.10+
- **Entry Point:** `main_v2_1.py`

### 8.2 Related Documents
- ULGEN Architecture Documentation
- Qt6 Styling Guide
- Industrial UI Design Patterns

---

*Document prepared for ULGEN GUI v2.1 release*
