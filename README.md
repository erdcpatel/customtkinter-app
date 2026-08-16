# ⚡ CustomTkinter Studio & Enterprise Automation Hub

A modular, multi-page desktop application built with Python 3 and [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter). Designed both as a full-featured developer & automation suite and as a production-grade template for building scalable desktop applications.

---

## 🌟 Key Highlights

* **🔌 Zero-Touch Plugin Architecture**: Add new feature pages simply by creating a file in `pages/`. Auto-discovered, categorized, and ordered without modifying the shell.
* **🛡️ Fault-Tolerant Error Boundaries**: If a single page has an exception or missing dependency, the rest of the application remains 100% operational with an in-app traceback and live hot-reload.
* **🧵 Thread-Safe Async Concurrency**: Run long-running tasks, file operations, and network requests on background threads without blocking the GUI.
* **🎨 Modern Dual-Theme Aesthetics**: Native Dark and Light appearance modes with real-time switching and custom accent color themes.
* **📊 Interactive Data & Visualizations**: Embedded Matplotlib charts with live click-to-filter, hover tooltips, and `CTkTable` data grids with column sorting and CSV export.
* **⚡ Real-Time Live Streaming**: Oscilloscope-style rolling telemetry charts and event streams with configurable refresh rates.
* **🗄️ Embedded SQLite Query Studio**: In-memory relational database explorer with schema browser, query templates, and CSV/JSON export.

---

## 📚 Documentation & Architecture Guides

* 📖 **[Developer Guide](docs/DEVELOPER_GUIDE.md)** — Complete step-by-step setup, cross-platform installation, and build manual.
* 🏛️ **[Architecture & Best Practices Blueprint](docs/ARCHITECTURE_AND_BEST_PRACTICES.md)** — Micro-frontend page systems, concurrency models, component lifecycles, and fault-tolerance contracts.
* 🤖 **[Add Page Agent Skill](.agents/skills/add-ctk-page/SKILL.md)** — Agent skill and templates for rapidly building new modules.

---

## 🚀 Quick Start

### 1. Prerequisites

* **Python 3.9+** with Tkinter support.
  * **macOS**: `brew install python-tk@3.11`
  * **Ubuntu/Debian**: `sudo apt install python3-tk`
  * **Fedora**: `sudo dnf install python3-tkinter`
  * **Windows**: Included with the official Python installer.

### 2. Installation

```bash
# Clone repository
git clone https://github.com/erdcpatel/customtkinter-app.git
cd customtkinter-app

# Create & activate virtual environment
python3 -m venv .venv

# macOS / Linux
source .venv/bin/activate
# Windows (cmd)
.venv\Scripts\activate.bat
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 3. Launch Application

```bash
# Using Python directly
python main.py

# Or use platform launcher scripts
./run.sh      # macOS / Linux
run.bat       # Windows Command Prompt
.\run.ps1     # Windows PowerShell
```

---

## 📑 Feature Pages Showcase

The application comes pre-loaded with **12 production-ready feature modules**:

| # | Page Module | Category | Description |
|---|---|---|---|
| **01** | **🖥️ System Dashboard** | System | Real-time CPU, RAM, Disk telemetry, host hardware info, and quick launch triggers. |
| **02** | **⚡ Automation Hub** | Automation | Multi-threaded file organizer, SHA-256 hash generator, and duplicate file scanner. |
| **03** | **🌐 REST API Tester** | Development | HTTP client & Webhook requester with JSON formatting and response headers inspection. |
| **04** | **🔄 Data Tools** | Automation | String case transformer, live RegEx sandbox, and bi-directional CSV ↔ JSON converter. |
| **05** | **🎨 Widget Gallery** | Custom | Live interactive catalog of CustomTkinter widgets with copyable code snippets. |
| **06** | **⚙️ Settings & Page Manager** | System | App configuration, theme settings, log level, and runtime page hot-reloading. |
| **07** | **🐙 GitHub PR Manager** | Development | Multi-repo Pull Request monitor and search using PyGithub and stored PAT token. |
| **08** | **🩺 API Health Monitor** | Analytics | Synthetic uptime monitor with custom rules, SLA latency checks, and alert badges. |
| **09** | **📈 Data Analytics & Tables** | Analytics | `CTkTable` data grid with column header sorting (▲/▼), filters, and interactive Matplotlib charts. |
| **10** | **🧩 Ecosystem Extensions** | Custom | Live playground for `CTkTable`, `CTkMessagebox`, `CTkColorPicker`, and `CTkToolTip`. |
| **11** | **⚡ Live Telemetry Stream** | Analytics | Real-time streaming dashboard with rolling line charts (last 30s), event ticker, and stress simulation. |
| **12** | **🗄️ SQL Database Studio** | Development | In-memory relational SQLite query explorer with schema browser, templates, and CSV/JSON export. |

---

## ➕ Adding a New Page (In Under 2 Minutes)

Creating a new page requires **zero modifications** to existing code:

1. Create `pages/13_my_new_tool.py`:
```python
from __future__ import annotations
import customtkinter as ctk
from core.base_page import BasePage

PAGE_METADATA = {
    "title": "My New Tool",
    "icon": "✨",
    "order": 13,
    "category": "Tools",
    "description": "Short description of what this page does."
}

class MyNewToolPage(BasePage):
    def __init__(self, parent: ctk.CTkBaseClass, app):
        super().__init__(parent, app)
        self.create_header(PAGE_METADATA["title"], PAGE_METADATA["description"])
        
        card = self.create_card(self)
        card.pack(fill="x", padx=24, pady=10)
        
        btn = ctk.CTkButton(card, text="Trigger Action", command=self._on_action)
        btn.pack(padx=16, pady=16)

    def _on_action(self):
        self.show_toast("Success", "Action executed cleanly!", level="success")
```
2. Restart or click **🔄 Reload Pages** in Settings: the page automatically appears in the sidebar!

---

## 🧪 Running Automated Tests

Run unit tests for core utilities, configuration persistence, and dynamic loader isolation:

```bash
python -m unittest discover tests
```

---

## 📄 License

Distributed under the **MIT License**. Free for personal and commercial use.
