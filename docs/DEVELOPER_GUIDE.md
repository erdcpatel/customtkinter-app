# CustomTkinter Studio — Developer Guide

Build a modular, multi-page desktop application from scratch using [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter), Python's modern dark-themed GUI framework.

This guide is **fully OS-agnostic** and works on **macOS**, **Linux**, and **Windows**.

> 💡 **Looking for Deep Architectural Blueprints & Production Best Practices?**
> See [ARCHITECTURE_AND_BEST_PRACTICES.md](ARCHITECTURE_AND_BEST_PRACTICES.md) for detailed contracts on micro-frontend plugin systems, error boundaries, threading & dispatch models, and lifecycle teardown rules.

---

## Table of Contents

0. [Architecture & Best Practices Guide](ARCHITECTURE_AND_BEST_PRACTICES.md) *(Dedicated Deep-Dive)*
1. [Prerequisites](#1-prerequisites)
2. [Project Setup](#2-project-setup)
3. [Architecture Overview](#3-architecture-overview)
4. [Core Framework](#4-core-framework)
    - [4.1 Configuration (`core/config.py`)](#41-configuration)
    - [4.2 Logger (`core/logger.py`)](#42-logger)
    - [4.3 Background Worker (`core/worker.py`)](#43-background-worker)
    - [4.4 Base Page (`core/base_page.py`)](#44-base-page)
    - [4.5 Page Loader (`core/page_loader.py`)](#45-page-loader)
5. [Reusable Components](#5-reusable-components)
    - [5.1 Sidebar Navigation](#51-sidebar-navigation)
    - [5.2 Toast Notifications](#52-toast-notifications)
    - [5.3 Error Boundary](#53-error-boundary)
    - [5.4 Metric Card](#54-metric-card)
    - [5.5 Log Console](#55-log-console)
6. [Main Application Entry Point](#6-main-application-entry-point)
7. [Adding Pages](#7-adding-pages)
8. [Theming & Appearance](#8-theming--appearance)
9. [Threading & Async Work](#9-threading--async-work)
10. [Embedding Matplotlib Charts](#10-embedding-matplotlib-charts)
11. [Third-Party Ecosystem Extensions](#11-third-party-ecosystem-extensions)
12. [Testing](#12-testing)
13. [Running the Application](#13-running-the-application)
14. [Common Pitfalls & Gotchas](#14-common-pitfalls--gotchas)
15. [Project Checklist](#15-project-checklist)

---

## 1. Prerequisites

### Required Software

| Software   | Minimum Version | Installation                                                             |
|------------|-----------------|--------------------------------------------------------------------------|
| Python     | 3.9+            | [python.org](https://www.python.org/downloads/) or system package manager |
| Tcl/Tk     | 8.6+            | Usually bundled with Python; see platform notes below                     |
| pip        | 21+             | Included with Python                                                     |
| Git        | 2.30+           | [git-scm.com](https://git-scm.com/)                                     |

### Platform-Specific Tkinter Notes

**macOS (Homebrew)**:
```bash
brew install python-tk@3.11    # Match your Python version
```

**Ubuntu / Debian**:
```bash
sudo apt-get install python3-tk
```

**Fedora / RHEL**:
```bash
sudo dnf install python3-tkinter
```

**Windows**:
Tkinter is bundled with the standard Python installer from python.org. Ensure "tcl/tk and IDLE" is checked during installation.

### Verify Tkinter Works
```bash
python3 -c "import tkinter; print('Tkinter OK:', tkinter.TkVersion)"
```

---

## 2. Project Setup

### Create Project Structure

```bash
mkdir customtkinter-app && cd customtkinter-app

# Create directory tree
mkdir -p core components pages utils tests docs
touch core/__init__.py components/__init__.py pages/__init__.py utils/__init__.py tests/__init__.py
touch main.py requirements.txt
```

### Virtual Environment (Recommended)

```bash
# Create virtual environment
python3 -m venv .venv

# Activate it
# macOS / Linux:
source .venv/bin/activate
# Windows (cmd):
.venv\Scripts\activate.bat
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
```

### Install Dependencies

Create `requirements.txt`:
```
customtkinter>=6.0.0
pillow>=10.0.0
requests>=2.31.0
psutil>=5.9.0
matplotlib>=3.8.0
```

Optional ecosystem extensions:
```
CTkTable>=1.1
CTkMessagebox>=2.7
CTkColorPicker>=0.9.0
ctktooltip>=0.9
PyGithub>=2.1.0
```

Install:
```bash
pip install -r requirements.txt
```

### Final Directory Layout

```
customtkinter-app/
├── main.py                          # Application entry point & window
├── requirements.txt                 # Python dependencies
├── run.sh                           # (Optional) launcher script
│
├── core/                            # Framework internals
│   ├── __init__.py
│   ├── config.py                    # Persistent JSON configuration
│   ├── logger.py                    # Centralized logging + UI handler
│   ├── worker.py                    # Thread-safe background task runner
│   ├── base_page.py                 # Base class all pages inherit from
│   └── page_loader.py              # Dynamic page discovery & error isolation
│
├── components/                      # Shared reusable UI widgets
│   ├── __init__.py
│   ├── sidebar.py                   # Left vertical navigation panel
│   ├── toast.py                     # Floating alert notifications
│   ├── error_boundary.py           # Fault-tolerant error display
│   ├── metric_card.py              # KPI statistics card widget
│   └── log_console.py             # Scrollable log output viewer
│
├── pages/                           # Auto-discovered feature pages
│   ├── __init__.py
│   ├── 01_dashboard.py             # System metrics & overview
│   ├── 02_my_feature.py            # Your feature page
│   └── template_page.py.example    # Starter boilerplate
│
├── utils/                           # Shared utility functions
│   ├── __init__.py
│   ├── sys_info.py                 # System information helpers
│   ├── file_ops.py                 # File operation utilities
│   └── formatters.py              # String/data formatting helpers
│
├── tests/                           # Unit & integration tests
│   ├── __init__.py
│   └── test_app.py
│
└── docs/                            # Documentation
    └── DEVELOPER_GUIDE.md           # This file
```

---

## 3. Architecture Overview

```
┌───────────────────────────────────────────────────────┐
│                     main.py (App)                     │
│                                                       │
│  ┌─────────┐  ┌───────────────────────────────────┐   │
│  │         │  │        Content Container           │   │
│  │ Sidebar │  │  ┌─────────────────────────────┐   │   │
│  │  (nav)  │  │  │   Active Page (BasePage)    │   │   │
│  │         │  │  │                             │   │   │
│  │ ● Page1 │──│──│  on_mount() / on_unmount()  │   │   │
│  │   Page2 │  │  │  on_theme_changed()         │   │   │
│  │   Page3 │  │  │  run_async() / show_toast() │   │   │
│  │   ...   │  │  │                             │   │   │
│  │         │  │  └─────────────────────────────┘   │   │
│  │ [Theme] │  │                                     │   │
│  └─────────┘  └───────────────────────────────────┘   │
│                                                       │
│  ┌─────────────────────────────────────────────────┐  │
│  │ Toast Notification (floating overlay)            │  │
│  └─────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────┘
         │                    │                  │
    ┌────┴────┐         ┌────┴────┐        ┌────┴─────┐
    │ config  │         │ logger  │        │  worker  │
    │ (JSON)  │         │ (UI+IO) │        │ (Thread) │
    └─────────┘         └─────────┘        └──────────┘
```

### Key Design Principles

| Principle               | Implementation                                                                       |
|-------------------------|---------------------------------------------------------------------------------------|
| **Modular Pages**       | Each page is a standalone `.py` file auto-discovered from `pages/`                    |
| **Error Isolation**     | Failed pages show `ErrorBoundaryPage` without crashing the app                        |
| **Hot Reload**          | Pages can be reloaded at runtime from Settings without restarting                      |
| **Thread Safety**       | `BackgroundWorker` + `TaskContext` dispatches results via `root.after()`               |
| **Persistent Config**   | `AppConfig` saves/loads JSON settings to `~/.customtkinter_app/config.json`           |
| **Lifecycle Hooks**     | Pages receive `on_mount()`, `on_unmount()`, `on_theme_changed()` calls automatically  |

---

## 4. Core Framework

### 4.1 Configuration

**File**: `core/config.py`

`AppConfig` provides persistent key-value settings stored as JSON:

```python
from core.config import AppConfig

config = AppConfig()                   # Loads from ~/.customtkinter_app/config.json
config.get("my_key", "default_value")  # Read
config.set("my_key", "new_value")      # Write + auto-save
config.appearance_mode                 # Property shortcut for "appearance_mode"
config.color_theme                     # Property shortcut for "color_theme"
```

**Features**:
- Auto-creates config directory and file on first launch
- Default settings fallback via `DEFAULT_SETTINGS` dict
- Listener callbacks notified on any setting change: `config.add_listener(callback)`
- Thread-safe file I/O with graceful error recovery

**Adding custom defaults** — extend `DEFAULT_SETTINGS`:
```python
DEFAULT_SETTINGS = {
    # ... existing defaults ...
    "my_feature_enabled": True,
    "api_base_url": "https://api.example.com",
}
```

### 4.2 Logger

**File**: `core/logger.py`

Dual-output logging to both terminal (stdout) and in-app UI console:

```python
from core.logger import setup_logger, subscribe_ui_logs

logger = setup_logger("INFO")          # Initialize once
logger.info("Application started")     # Writes to stdout + UI subscribers

# Subscribe a UI widget to receive live log entries
subscribe_ui_logs(lambda level, ts, msg: my_textbox.insert("end", msg))
```

**Components**:
- `UILogHandler`: Custom `logging.Handler` that dispatches formatted records to registered callbacks
- `subscribe_ui_logs()` / `unsubscribe_ui_logs()`: Register/unregister UI consumers
- Format: `[HH:MM:SS] [LEVEL] [customtkinter_app]: message`

### 4.3 Background Worker

**File**: `core/worker.py`

Thread-safe async task runner that dispatches results back to the Tkinter main loop:

```python
# Inside a BasePage subclass:
def _start_heavy_task(self):
    self.run_async(
        target=self._do_work,          # Function to run in background thread
        args=(param1, param2),
        on_progress=self._on_progress, # (value: float, text: str) -> None
        on_success=self._on_done,      # (result: Any) -> None
        on_error=self._on_fail,        # (error: Exception, traceback: str) -> None
    )

def _do_work(self, param1, param2, context: TaskContext):
    for i in range(100):
        context.check_cancelled()      # Raises InterruptedError if cancelled
        context.set_progress(i / 100, f"Step {i}...")
        # ... do heavy work ...
    return result
```

**Key concepts**:
- `TaskContext` is auto-injected if the target function accepts a `context` or `ctx` parameter
- All callbacks (`on_progress`, `on_success`, `on_error`, `on_complete`) run on the main Tkinter thread via `root.after(0, ...)`
- `worker.cancel()` sets a cancellation event; tasks must cooperatively check `context.is_cancelled`

> **⚠️ Critical Rule**: Never modify Tkinter widgets directly from a background thread. Always use `root.after()` or the `TaskContext` helpers.

### 4.4 Base Page

**File**: `core/base_page.py`

Abstract base class that all dynamic pages inherit from:

```python
class BasePage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app               # Reference to main App window
        self.config = app.config     # AppConfig instance
        self.logger = app.logger     # Python logger
        self.worker = BackgroundWorker(self)
```

**Lifecycle hooks** (override in subclasses):

| Hook                                        | When Called                                    | Use Case                                                  |
|---------------------------------------------|------------------------------------------------|-----------------------------------------------------------|
| `on_mount()`                                | User navigates TO this page                    | Start timers, refresh data, begin polling                 |
| `on_unmount()`                              | User navigates AWAY from this page             | Cancel timers, close connections, cleanup resources        |
| `on_theme_changed(mode, color_theme)`       | Appearance mode or color theme is changed      | Re-render charts, update custom-painted elements          |

**Built-in helpers**:

| Helper                            | Description                                           |
|-----------------------------------|-------------------------------------------------------|
| `self.show_toast(title, msg)`     | Display floating alert notification                   |
| `self.navigate_to(page_id)`      | Navigate to another page                              |
| `self.run_async(target, ...)`     | Run function in background thread                     |
| `self.create_header(title, sub)`  | Render standard page header                           |
| `self.create_card(parent)`        | Create rounded surface card container                 |

### 4.5 Page Loader

**File**: `core/page_loader.py`

`PageRegistry` automatically discovers, loads, and manages page modules:

**Discovery rules**:
1. Scans `pages/` directory for `*.py` files
2. Ignores files starting with `_` or `.` and `__init__.py`
3. Sorts by filename alphabetically (hence the `01_`, `02_` prefix convention)
4. Extracts `PAGE_METADATA` dict from each module for sidebar title, icon, order, and category
5. Finds the first class that inherits from `BasePage` (filtered by `obj.__module__ == module.__name__`)

**Error isolation**:
- Import errors → `ErrorBoundaryPage` with traceback viewer and reload button
- Instantiation errors → Same `ErrorBoundaryPage` fallback
- Other pages remain fully functional

**Page caching**:
- Pages are instantiated once and cached in `self.instances`
- `reload_page()` forces re-import and re-instantiation (hot reload)

---

## 5. Reusable Components

### 5.1 Sidebar Navigation

**File**: `components/sidebar.py`

- Left vertical panel (230px wide) with app branding
- Auto-grouped by category from `PAGE_METADATA`
- Active page highlighted with bold text and background fill
- Bottom footer: Appearance Mode dropdown + Color Theme selector

### 5.2 Toast Notifications

**File**: `components/toast.py`

Floating overlay alerts positioned at top-right:

```python
self.show_toast("Title", "Description message", level="success", duration_ms=3500)
```

| Level     | Border Color | Icon |
|-----------|-------------|------|
| `info`    | Blue        | ℹ️   |
| `success` | Green       | ✅   |
| `warning` | Yellow      | ⚠️   |
| `error`   | Red         | ❌   |

### 5.3 Error Boundary

**File**: `components/error_boundary.py`

Automatic fallback UI when a page fails:
- Red-bordered card with error details
- Full traceback viewer in monospace font
- "Reload Page" and "Copy Traceback" action buttons
- Implements stub lifecycle methods so the app treats it like a normal page

### 5.4 Metric Card

**File**: `components/metric_card.py`

KPI statistics display card:

```python
from components.metric_card import MetricCard

card = MetricCard(parent, title="CPU Usage", value="42%", subtitle="Avg load", icon="🖥️", has_progress=True)
card.update_value("68%", subtitle="High load", progress=0.68)
```

### 5.5 Log Console

**File**: `components/log_console.py`

Scrollable real-time log viewer subscribing to `UILogHandler`:
- Level filtering (DEBUG, INFO, WARNING, ERROR)
- Text search with highlight
- Auto-scroll toggle
- Copy-to-clipboard button

---

## 6. Main Application Entry Point

**File**: `main.py`

The `App` class (`ctk.CTk`) is the root window:

```python
class App(ctk.CTk):
    def __init__(self):
        # 1. Initialize config & logger
        # 2. Set appearance mode & color theme
        # 3. Configure window geometry (centered)
        # 4. Build layout: Sidebar (left) + Content Container (right)
        # 5. Create PageRegistry and discover pages
        # 6. Navigate to last active page (or first page)
        # 7. Register WM_DELETE_WINDOW cleanup handler
```

**Key methods**:

| Method                                | Purpose                                              |
|---------------------------------------|------------------------------------------------------|
| `navigate_to(page_id)`               | Unmount current page, mount new page, update sidebar |
| `reload_page(page_id)`               | Hot-reload a single page file                        |
| `reload_all_pages()`                 | Re-scan `pages/` directory and rebuild navigation    |
| `show_toast(title, msg, level)`      | Create and display a toast notification              |
| `set_appearance_mode(mode)`          | Change Dark/Light/System and notify active page      |
| `set_color_theme(theme)`             | Change accent color theme                            |

**Navigation flow**:
1. `Sidebar` button click → `app.navigate_to(page_id)`
2. Old page receives `on_unmount()` → `pack_forget()`
3. New page retrieved from cache or freshly instantiated → `pack()` → `on_mount()`
4. Sidebar button highlight updated
5. Active page ID persisted to config

---

## 7. Adding Pages

### Step-by-Step

1. **Create a new file** in `pages/` with the naming convention `NN_snake_case_name.py`
   - The `NN_` prefix controls sidebar ordering (e.g., `12_my_tool.py`)
   - Files without the digit prefix get `order=999` (appear at the bottom)

2. **Define `PAGE_METADATA`** dict at module level:
   ```python
   PAGE_METADATA = {
       "title": "My Tool",          # Sidebar display name
       "icon": "🔧",                # Sidebar icon (emoji)
       "order": 12,                 # Sort order in sidebar
       "category": "Tools",         # Sidebar group header
       "description": "Short description of what this page does."
   }
   ```

3. **Create a page class** inheriting from `BasePage`:
   ```python
   from core.base_page import BasePage
   import customtkinter as ctk

   class MyToolPage(BasePage):
       def __init__(self, parent, app):
           super().__init__(parent, app)
           self.create_header(title="My Tool", subtitle="Description here")
           self._build_ui()

       def _build_ui(self):
           scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
           scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))

           card = self.create_card(scroll)
           card.pack(fill="x", pady=(0, 16))
           # ... add widgets to card ...
   ```

4. **Restart the app** (or use Settings → Reload Pages for hot reload)

### Template

A complete working template is available at `pages/template_page.py.example`. Copy and rename it:

```bash
cp pages/template_page.py.example pages/12_my_new_tool.py
```

### Naming Rules

| Convention                   | Example                      | Effect                                |
|------------------------------|------------------------------|---------------------------------------|
| `NN_name.py`                | `05_widget_gallery.py`       | Order=5, Title="Widget Gallery"       |
| `name.py` (no prefix)      | `my_tool.py`                 | Order=999, Title="My Tool"            |
| `_name.py` (underscore)    | `_helper.py`                 | **Ignored** by page loader            |
| `template_page.py.example` | —                            | **Ignored** (not `.py`)               |

---

## 8. Theming & Appearance

CustomTkinter provides built-in theming:

```python
# Appearance modes: "System", "Dark", "Light"
ctk.set_appearance_mode("Dark")

# Color themes: "blue", "dark-blue", "green"
ctk.set_default_color_theme("blue")
```

### Dual-Value Color Tuples

CustomTkinter widgets accept color tuples `(light_color, dark_color)`:

```python
label = ctk.CTkLabel(parent, text_color=("gray30", "gray80"))
card = ctk.CTkFrame(parent, fg_color=("gray92", "gray17"))
```

The framework automatically picks the right color based on the current appearance mode.

### Theme-Aware Custom Rendering

For custom-drawn elements (e.g., Matplotlib charts), detect the mode and adapt:

```python
def on_theme_changed(self, mode, color_theme):
    is_dark = ctk.get_appearance_mode() == "Dark"
    bg = "#1e1e1e" if is_dark else "#f3f3f3"
    text = "#e6edf3" if is_dark else "#24292f"
    # Re-render chart with updated colors...
```

---

## 9. Threading & Async Work

### The Golden Rule

> **Never modify Tkinter widgets from a background thread.** Tkinter is not thread-safe. All UI updates must happen on the main thread.

### Using `BackgroundWorker`

```python
class MyPage(BasePage):
    def _start_task(self):
        self.run_async(
            target=self._heavy_computation,
            on_progress=lambda val, txt: self.progress_bar.set(val),
            on_success=lambda result: self.show_toast("Done", str(result)),
            on_error=lambda err, tb: self.show_toast("Failed", str(err), level="error"),
        )

    def _heavy_computation(self, context: TaskContext):
        for i in range(100):
            context.check_cancelled()       # Cooperative cancellation
            context.set_progress(i / 100)   # Thread-safe progress update
            time.sleep(0.05)
        return "Computation complete"
```

### Using `self.after()` for Periodic Tasks

For live-updating dashboards, use Tkinter's built-in timer:

```python
class LivePage(BasePage):
    def on_mount(self):
        self._is_active = True
        self._tick()

    def on_unmount(self):
        self._is_active = False
        super().on_unmount()

    def _tick(self):
        if not self._is_active:
            return
        self._update_metrics()              # Refresh UI
        self._timer_id = self.after(1000, self._tick)  # Schedule next tick
```

> **⚠️ Important**: Always guard `self.after()` loops with a boolean flag checked in `on_unmount()`. Otherwise the timer persists after navigation and causes `TclError: NULL main window`.

---

## 10. Embedding Matplotlib Charts

### Setup

```python
import matplotlib
matplotlib.use("TkAgg")  # MUST set backend before importing pyplot
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
```

### Creating a Chart

```python
fig = Figure(figsize=(8, 4), dpi=100, facecolor="#1e1e1e")
ax = fig.add_subplot(111)
ax.plot([1, 2, 3], [4, 5, 6])

canvas = FigureCanvasTkAgg(fig, master=parent_frame)
canvas.draw()
canvas.get_tk_widget().pack(fill="both", expand=True)
```

### Cleanup on Navigation

```python
def on_unmount(self):
    if self.chart_canvas:
        self.chart_canvas.get_tk_widget().destroy()
        self.chart_canvas = None
    if self.fig:
        plt.close(self.fig)
        self.fig = None
    super().on_unmount()
```

### Known Gotchas

| Issue                                           | Solution                                                  |
|-------------------------------------------------|-----------------------------------------------------------|
| `Axes.pie()` doesn't accept `picker=True`       | Set `wedge.set_picker(True)` on each wedge after creation |
| Misaligned tick labels warning                  | Call `ax.set_xticks(...)` before `ax.set_xticklabels(...)`|
| Chart doesn't update on theme change            | Override `on_theme_changed()` and re-render               |
| `TclError` on close                            | Always `plt.close(fig)` in `on_unmount()`                 |

---

## 11. Third-Party Ecosystem Extensions

### CTkTable

Data grid with header colors and click callbacks:

```python
from CTkTable import CTkTable

# Data must be a 2D list: [[header_row], [row1], [row2], ...]
data = [["Name", "Age", "Dept"], ["Alice", "30", "Eng"], ["Bob", "25", "Sales"]]

table = CTkTable(
    master=parent,
    values=data,
    header_color="gray30",
    colors=["gray17", "gray14"],
    hover_color="gray22",
    command=lambda cell: print(f"Clicked row={cell['row']}, col={cell['column']}")
)
```

> **⚠️ Pitfall**: `CTkTable.__init__` signature is `(master, rows, columns, ...)`. If you pass `(container, self.app)` as positional args (like BasePage), the second arg is interpreted as `rows` → `TypeError: 'App' object cannot be interpreted as an integer`. Always use keyword arguments.

### CTkMessagebox

Modal dialog boxes:

```python
from CTkMessagebox import CTkMessagebox

result = CTkMessagebox(title="Confirm", message="Are you sure?", icon="question", option_1="Yes", option_2="No")
if result.get() == "Yes":
    # proceed
```

### CTkColorPicker

Interactive color picker widget:

```python
from CTkColorPicker import AskColor

color = AskColor()  # Returns selected hex color string
```

### CTkToolTip

Hover tooltips for any widget:

```python
from CTkToolTip import CTkToolTip

button = ctk.CTkButton(parent, text="Hover me")
CTkToolTip(button, message="This is a tooltip", delay=0.3)
```

---

## 12. Testing

### Unit Test Structure

```python
# tests/test_app.py
import unittest
import tempfile
from pathlib import Path
from core.config import AppConfig

class TestAppConfig(unittest.TestCase):
    def test_default_settings(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = AppConfig(config_dir=Path(d))
            self.assertEqual(cfg.appearance_mode, "System")

    def test_set_and_get(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = AppConfig(config_dir=Path(d))
            cfg.set("test_key", 42)
            self.assertEqual(cfg.get("test_key"), 42)

    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            cfg1 = AppConfig(config_dir=Path(d))
            cfg1.set("persistent", "value")
            cfg2 = AppConfig(config_dir=Path(d))
            self.assertEqual(cfg2.get("persistent"), "value")
```

### Running Tests

```bash
python -m unittest discover tests
```

> **Note**: GUI tests that require a running Tk main loop are difficult to unit test. Focus on testing `core/` and `utils/` modules. For pages, use integration testing by launching the app.

---

## 13. Running the Application

### Direct Python

```bash
python main.py
```

### Cross-Platform Launcher Script

**`run.sh`** (macOS / Linux):
```bash
#!/usr/bin/env bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/.venv/bin/activate"
python "$SCRIPT_DIR/main.py" "$@"
```

**`run.bat`** (Windows):
```batch
@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python main.py %*
```

**`run.ps1`** (Windows PowerShell):
```powershell
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
& "$scriptDir\.venv\Scripts\Activate.ps1"
python "$scriptDir\main.py" @args
```

---

## 14. Common Pitfalls & Gotchas

### Page Loading

| Pitfall                                                    | Explanation & Fix                                                                                                |
|------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|
| `ImportError: parent 'pages' not in sys.modules`           | Don't use `importlib.reload()` for pages. Use `importlib.util.spec_from_file_location()` with a unique module name. |
| Page class not found                                       | Ensure `obj.__module__ == module.__name__` filter is used in `inspect.getmembers()` to avoid picking up imported classes. |
| Third-party class detected as page class                  | Same filter above prevents `CTkTable`, `BasePage`, etc. from being mistakenly identified.                        |

### Tkinter Threading

| Pitfall                                           | Fix                                                              |
|---------------------------------------------------|------------------------------------------------------------------|
| `RuntimeError: main thread is not in main loop`  | Never call widget methods from background threads. Use `root.after()`. |
| `TclError: NULL main window`                     | Cancel all `self.after()` timers in `on_unmount()`.             |

### Matplotlib

| Pitfall                                         | Fix                                                                |
|-------------------------------------------------|--------------------------------------------------------------------|
| Blank chart / no display                        | Must set `matplotlib.use("TkAgg")` before importing `pyplot`.     |
| Memory leak with charts                        | Always call `plt.close(fig)` when destroying canvas.              |
| Charts don't update in Dark mode               | Override `on_theme_changed()` and re-render with new colors.      |

### General CustomTkinter

| Pitfall                                       | Fix                                                                    |
|-----------------------------------------------|------------------------------------------------------------------------|
| Color theme change requires restart           | `set_default_color_theme()` only affects new widgets. Save and restart. |
| `CTkScrollableFrame` doesn't scroll           | Ensure it has a fixed height or is in a packing layout with `expand`.  |
| Text not visible in some themes               | Use `(light_color, dark_color)` tuples instead of single color strings.|

---

## 15. Project Checklist

Use this checklist when building from scratch:

- [ ] Python 3.9+ installed with Tkinter support
- [ ] Virtual environment created and activated
- [ ] `requirements.txt` with all dependencies
- [ ] `core/config.py` — Persistent settings
- [ ] `core/logger.py` — Centralized logging
- [ ] `core/worker.py` — Background task runner
- [ ] `core/base_page.py` — Base class with lifecycle hooks
- [ ] `core/page_loader.py` — Dynamic page discovery
- [ ] `components/sidebar.py` — Navigation panel
- [ ] `components/toast.py` — Alert notifications
- [ ] `components/error_boundary.py` — Fault-tolerant error display
- [ ] `main.py` — App window with layout and navigation
- [ ] At least one page in `pages/` (e.g., `01_dashboard.py`)
- [ ] `template_page.py.example` — Boilerplate for new pages
- [ ] Unit tests in `tests/`
- [ ] Cross-platform launcher scripts

---

## Next Steps

- **Add a new page**: Copy `template_page.py.example` → `pages/NN_name.py` and customize
- **Add reusable components**: Create new widgets in `components/` and import them in pages
- **Add shared utilities**: Put helper functions in `utils/` modules
- **Persist page-specific settings**: Use `self.config.set("page_key", value)` in your pages
- **Ship as executable**: Use [PyInstaller](https://pyinstaller.org/) or [Nuitka](https://nuitka.net/) for distribution

---

*This guide was generated from the CustomTkinter Studio codebase. For the latest source code, see the project repository.*
