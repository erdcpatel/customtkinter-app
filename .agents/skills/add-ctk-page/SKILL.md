---
name: add-ctk-page
description: >-
  Use this skill when the user asks to add a new page, tab, module, or feature
  to the CustomTkinter multi-page application. Provides the exact file structure,
  naming conventions, PAGE_METADATA format, BasePage lifecycle hooks, and
  verification steps needed to create a fully functional auto-discovered page.
---

# Add a New Page to CustomTkinter Studio

Follow these steps exactly to add a new page that will be auto-discovered by the `PageRegistry` and appear in the sidebar navigation.

> 📖 **Related Documentation:**
> - [Developer Guide](../../docs/DEVELOPER_GUIDE.md) — Complete end-to-end setup and build guide.
> - [Architecture & Best Practices](../../docs/ARCHITECTURE_AND_BEST_PRACTICES.md) — Lifecycle contracts, threading models, and fault-tolerance rules.

---

## Step 1: Choose Filename

Create a Python file in the `pages/` directory following the naming convention:

```
pages/{NN}_{snake_case_name}.py
```

- **`NN`** = Two-digit order number (controls sidebar position). Check existing pages to pick the next available number.
- **`snake_case_name`** = Descriptive name using underscores.

**Examples**: `12_my_tool.py`, `13_data_viewer.py`, `14_log_analyzer.py`

**Discovery rules**:
- Only `*.py` files are loaded.
- Files starting with `_` or `.` are **ignored**.
- `__init__.py` is **ignored**.
- `.py.example` files are **ignored** (not `.py` extension).

---

## Step 2: Define PAGE_METADATA

Every page module **must** define a `PAGE_METADATA` dictionary at the **module level** (outside the class):

```python
PAGE_METADATA = {
    "title": "My Tool Name",                    # Required: Sidebar display text
    "icon": "🔧",                                # Required: Emoji icon for sidebar
    "order": 12,                                  # Required: Sort order (lower = higher)
    "category": "Tools",                          # Required: Sidebar group header
    "description": "Brief description of page."   # Optional: Used in headers/tooltips
}
```

**Available categories** (use existing ones for consistency):
- `"System"` — Dashboard, settings
- `"Automation"` — File operations, batch tasks
- `"Development"` — API testing, GitHub tools
- `"Analytics"` — Data dashboards, charts, monitoring
- `"Custom"` — User-defined tools

---

## Step 3: Create the Page Class

The page class **must**:
1. Inherit from `BasePage` (from `core.base_page`)
2. Accept `(parent: ctk.CTkBaseClass, app: App)` constructor signature
3. Call `super().__init__(parent, app)`
4. Be the **only** `BasePage` subclass defined in the module (the loader finds the first one)

### Minimal Template

```python
from __future__ import annotations
from typing import TYPE_CHECKING
import customtkinter as ctk

from core.base_page import BasePage

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "My New Page",
    "icon": "✨",
    "order": 12,
    "category": "Custom",
    "description": "Description of what this page does."
}


class MyNewPage(BasePage):
    """Page implementation."""

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)

        self.create_header(
            title=PAGE_METADATA["title"],
            subtitle=PAGE_METADATA["description"]
        )
        self._build_ui()

    def _build_ui(self):
        # Scrollable container (standard pattern)
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        # Card container (rounded surface)
        card = self.create_card(scroll)
        card.pack(fill="x", pady=(0, 16))

        # Add your widgets inside the card...
        ctk.CTkLabel(
            card,
            text="Hello from my new page!",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        ).pack(fill="x", padx=16, pady=14)

    # ---- Optional Lifecycle Hooks ----

    def on_mount(self):
        """Called when user navigates TO this page."""
        self.logger.info(f"Mounted {PAGE_METADATA['title']}")

    def on_unmount(self):
        """Called when user navigates AWAY. Clean up timers, connections, etc."""
        super().on_unmount()  # Cancels BackgroundWorker if running

    def on_theme_changed(self, mode: str, color_theme: str):
        """Called when appearance mode or color theme changes."""
        pass
```

### Full Template

A complete working template with action buttons, toast usage, and lifecycle hooks is available at:

```
pages/template_page.py.example
```

Copy it:
```bash
cp pages/template_page.py.example pages/12_my_new_tool.py
```

---

## Step 4: Available BasePage APIs

Inside your page class, you have access to:

| API                                           | Description                                                  |
|-----------------------------------------------|--------------------------------------------------------------|
| `self.app`                                    | Reference to the main `App` window                           |
| `self.config`                                 | `AppConfig` instance — `self.config.get(key)` / `.set(key)`  |
| `self.logger`                                 | Python `logging.Logger` — `self.logger.info("...")`          |
| `self.worker`                                 | `BackgroundWorker` instance for async tasks                  |
| `self.show_toast(title, msg, level)`          | Display floating alert (`info`, `success`, `warning`, `error`) |
| `self.navigate_to(page_id)`                   | Navigate to another page by its stem name                    |
| `self.run_async(target, on_success=..., ...)`| Run a function in a background thread safely                 |
| `self.create_header(title, subtitle)`         | Render the standard page header frame                        |
| `self.create_card(parent)`                    | Create a rounded card surface frame                          |

### Background Tasks Pattern

```python
def _start_work(self):
    self.run_async(
        target=self._do_heavy_work,
        on_progress=lambda v, t: self.progress.set(v),
        on_success=lambda r: self.show_toast("Done", str(r), level="success"),
        on_error=lambda e, tb: self.show_toast("Error", str(e), level="error"),
    )

def _do_heavy_work(self, context):
    for i in range(100):
        context.check_cancelled()
        context.set_progress(i / 100, f"Processing {i}%")
    return "result"
```

### Periodic Refresh Pattern (Live Dashboard)

```python
def on_mount(self):
    self._active = True
    self._tick()

def _tick(self):
    if not self._active:
        return
    self._refresh_data()
    self._timer = self.after(2000, self._tick)  # Every 2 seconds

def on_unmount(self):
    self._active = False
    if hasattr(self, '_timer') and self._timer:
        self.after_cancel(self._timer)
    super().on_unmount()
```

### Using Reusable Components

```python
from components.metric_card import MetricCard
from components.log_console import LogConsole

# Metric cards
card = MetricCard(parent, title="CPU", value="42%", icon="🖥️", has_progress=True)
card.update_value("68%", progress=0.68)

# Log console (subscribes to app logger automatically)
console = LogConsole(parent, self.app)
```

---

## Step 5: Verify the Page

### Quick Verification

1. **Restart the app** or use **Settings → Reload Pages** for hot reload.
2. Confirm the page appears in the sidebar under the correct category.
3. Click the sidebar button and verify the page renders without errors.

### Unit Test (Optional)

```python
# tests/test_my_page.py
import unittest

class TestMyPageMetadata(unittest.TestCase):
    def test_metadata_keys(self):
        from pages.12_my_new_tool import PAGE_METADATA
        self.assertIn("title", PAGE_METADATA)
        self.assertIn("icon", PAGE_METADATA)
        self.assertIn("order", PAGE_METADATA)
        self.assertIn("category", PAGE_METADATA)
```

### Run All Tests

```bash
python -m unittest discover tests
```

---

## Common Mistakes to Avoid

| Mistake                                                      | Fix                                                                                |
|--------------------------------------------------------------|------------------------------------------------------------------------------------|
| Forgetting `PAGE_METADATA`                                   | Page loads but gets generic title and order=999                                    |
| Importing `CTkTable` at top level and it's detected as page class | The loader filters by `obj.__module__ == module.__name__`, so this is handled. But avoid naming your class the same as an imported class. |
| Passing `(parent, app)` as positional args to third-party widget | `CTkTable(container, self.app)` → `self.app` is interpreted as `rows`. Use keyword args. |
| Not calling `super().__init__(parent, app)`                  | Breaks access to `self.config`, `self.logger`, `self.worker`, etc.                 |
| Not cancelling `self.after()` timers in `on_unmount()`       | Causes `TclError: NULL main window` when navigating away or closing                |
| Not calling `plt.close(fig)` for Matplotlib figures          | Memory leak; figures accumulate in memory                                          |
| Modifying widgets from a background thread                   | Use `self.run_async()` or `root.after(0, callback)` instead                        |

---

## Reference: Existing Pages

| File                            | Title                   | Category      | Features                                                   |
|---------------------------------|-------------------------|---------------|------------------------------------------------------------|
| `01_dashboard.py`               | System Dashboard        | System        | Live CPU/RAM/Disk, host info                               |
| `02_automation_hub.py`          | Automation Hub          | Automation    | File organizer, hasher, duplicate scanner                  |
| `03_api_tester.py`              | API Tester              | Development   | REST client, JSON formatter                                |
| `04_data_tools.py`              | Data Tools              | Automation    | String transforms, regex, CSV↔JSON                         |
| `05_widget_gallery.py`          | Widget Gallery          | Custom        | Interactive CTk widget playground                          |
| `06_settings.py`                | Settings                | System        | Preferences, page manager, hot reload                      |
| `07_github_pr_manager.py`       | GitHub PR Manager       | Development   | Multi-repo PR management with PyGithub                     |
| `08_api_health_monitor.py`      | API Health Monitor      | Analytics     | Uptime checks, custom rules, red alerts                    |
| `09_data_analytics_dashboard.py`| Data Analytics          | Analytics     | CTkTable, filters, sorting, Matplotlib charts              |
| `10_extensions_showcase.py`     | Extensions Showcase     | Custom        | CTkTable, CTkMessagebox, CTkColorPicker, CTkToolTip demos  |
| `11_live_telemetry_stream.py`   | Live Telemetry Stream   | Analytics     | Real-time rolling charts, event ticker, stress simulation  |
| `12_sqlite_studio.py`           | SQL Database Studio     | Development   | In-memory SQLite studio, schema browser, query templates, CTkTable export |
