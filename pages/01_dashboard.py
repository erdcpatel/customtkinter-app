from __future__ import annotations
import time
from typing import TYPE_CHECKING, Optional
import customtkinter as ctk

from core.base_page import BasePage
from components.metric_card import MetricCard
from utils.sys_info import get_system_overview, get_live_metrics

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "Dashboard",
    "icon": "📊",
    "order": 1,
    "category": "Main",
    "description": "System overview, live resource monitors, and quick automation launchpad."
}


class DashboardPage(BasePage):
    """
    Main overview dashboard featuring live CPU/RAM metrics,
    system hardware info, and quick automation triggers.
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self._refresh_job: Optional[str] = None
        self._is_active: bool = False

        self.create_header(
            title="System Dashboard",
            subtitle="Real-time system resource monitor and rapid automation launchpad"
        )
        self._build_ui()

    def _build_ui(self):
        # Scrollable container for dashboard
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        # --- Top Stat Cards Row ---
        stats_grid = ctk.CTkFrame(scroll, fg_color="transparent")
        stats_grid.pack(fill="x", pady=(0, 16))
        stats_grid.columnconfigure((0, 1, 2, 3), weight=1, uniform="stats")

        # Metric Cards
        self.cpu_card = MetricCard(
            stats_grid,
            title="CPU Usage",
            value="0.0%",
            subtitle="Logical Cores",
            icon="⚡",
            has_progress=True
        )
        self.cpu_card.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        self.ram_card = MetricCard(
            stats_grid,
            title="RAM Memory",
            value="0.0%",
            subtitle="Calculating...",
            icon="🧠",
            has_progress=True
        )
        self.ram_card.grid(row=0, column=1, padx=4, sticky="nsew")

        self.disk_card = MetricCard(
            stats_grid,
            title="Disk Usage",
            value="0.0%",
            subtitle="Root Drive",
            icon="💾",
            has_progress=True
        )
        self.disk_card.grid(row=0, column=2, padx=4, sticky="nsew")

        self.py_card = MetricCard(
            stats_grid,
            title="Python Runtime",
            value="v3.11",
            subtitle="CustomTkinter 6.0",
            icon="🐍"
        )
        self.py_card.grid(row=0, column=3, padx=(8, 0), sticky="nsew")

        # --- Middle Section: Quick Automation Triggers & System Info ---
        middle_row = ctk.CTkFrame(scroll, fg_color="transparent")
        middle_row.pack(fill="x", pady=(0, 16))
        middle_row.columnconfigure(0, weight=3)
        middle_row.columnconfigure(1, weight=2)

        # Quick Actions Card
        actions_card = self.create_card(middle_row)
        actions_card.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        act_title = ctk.CTkLabel(
            actions_card,
            text="🚀 Quick Automation Launchpad",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        act_title.pack(fill="x", padx=16, pady=(14, 8))

        act_desc = ctk.CTkLabel(
            actions_card,
            text="Trigger routine background automation tasks with a single click:",
            font=ctk.CTkFont(size=12),
            text_color=("gray40", "gray65"),
            anchor="w"
        )
        act_desc.pack(fill="x", padx=16, pady=(0, 12))

        # Button Grid
        btn_grid = ctk.CTkFrame(actions_card, fg_color="transparent")
        btn_grid.pack(fill="x", padx=16, pady=(0, 16))
        btn_grid.columnconfigure((0, 1), weight=1)

        b1 = ctk.CTkButton(
            btn_grid,
            text="📁 Run File Organizer",
            font=ctk.CTkFont(size=12),
            command=lambda: self.navigate_to("02_automation_hub")
        )
        b1.grid(row=0, column=0, padx=(0, 6), pady=4, sticky="ew")

        b2 = ctk.CTkButton(
            btn_grid,
            text="🌐 Test REST API",
            font=ctk.CTkFont(size=12),
            command=lambda: self.navigate_to("03_api_tester")
        )
        b2.grid(row=0, column=1, padx=(6, 0), pady=4, sticky="ew")

        b3 = ctk.CTkButton(
            btn_grid,
            text="🔤 Data & Text Transformer",
            font=ctk.CTkFont(size=12),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=lambda: self.navigate_to("04_data_tools")
        )
        b3.grid(row=1, column=0, padx=(0, 6), pady=4, sticky="ew")

        b4 = ctk.CTkButton(
            btn_grid,
            text="🎨 CustomTkinter Gallery",
            font=ctk.CTkFont(size=12),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=lambda: self.navigate_to("05_widget_gallery")
        )
        b4.grid(row=1, column=1, padx=(6, 0), pady=4, sticky="ew")

        # System Details Card
        sys_card = self.create_card(middle_row)
        sys_card.grid(row=0, column=1, padx=(8, 0), sticky="nsew")

        sys_title = ctk.CTkLabel(
            sys_card,
            text="💻 Host Environment",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        sys_title.pack(fill="x", padx=16, pady=(14, 8))

        self.sys_info_box = ctk.CTkLabel(
            sys_card,
            text="Gathering host details...",
            font=ctk.CTkFont(family="Courier", size=11),
            text_color=("gray30", "gray80"),
            justify="left",
            anchor="w"
        )
        self.sys_info_box.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        # --- Bottom Section: Background Task Demo ---
        task_card = self.create_card(scroll)
        task_card.pack(fill="x", pady=(0, 16))

        task_title = ctk.CTkLabel(
            task_card,
            text="⚙️ Threaded Task Runner Demo",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        task_title.pack(fill="x", padx=16, pady=(14, 6))

        task_desc = ctk.CTkLabel(
            task_card,
            text="Demonstrates asynchronous task execution without freezing the CustomTkinter UI.",
            font=ctk.CTkFont(size=12),
            text_color=("gray40", "gray65"),
            anchor="w"
        )
        task_desc.pack(fill="x", padx=16, pady=(0, 10))

        # Control Row
        ctrl_row = ctk.CTkFrame(task_card, fg_color="transparent")
        ctrl_row.pack(fill="x", padx=16, pady=(0, 14))

        self.start_task_btn = ctk.CTkButton(
            ctrl_row,
            text="▶ Start Demo Task (5s)",
            width=160,
            command=self._start_demo_task
        )
        self.start_task_btn.pack(side="left", padx=(0, 12))

        self.task_pbar = ctk.CTkProgressBar(ctrl_row, width=220)
        self.task_pbar.set(0)
        self.task_pbar.pack(side="left", fill="x", expand=True, padx=(0, 12))

        self.task_status_lbl = ctk.CTkLabel(
            ctrl_row,
            text="Idle",
            font=ctk.CTkFont(size=12),
            text_color=("gray50", "gray60"),
            width=100,
            anchor="w"
        )
        self.task_status_lbl.pack(side="left")

    # ----------------------------------------------------
    # Metric Polling Lifecycle
    # ----------------------------------------------------
    def on_mount(self):
        self._is_active = True
        self._load_static_info()
        self._poll_metrics()

    def on_unmount(self):
        self._is_active = False
        if self._refresh_job:
            try:
                self.after_cancel(self._refresh_job)
            except Exception:
                pass
            self._refresh_job = None
        super().on_unmount()

    def _load_static_info(self):
        overview = get_system_overview()
        text = (
            f"OS:        {overview['os']} ({overview['architecture']})\n"
            f"Release:   {overview['os_release']}\n"
            f"Python:    {overview['python_version']}\n"
            f"CPU Cores: {overview['cpu_count_physical']} Phys / {overview['cpu_count_logical']} Log\n"
            f"Total RAM: {overview['ram_total_gb']} GB\n"
            f"Total Disk:{overview['disk_total_gb']} GB"
        )
        self.sys_info_box.configure(text=text)
        self.py_card.update_value(f"v{overview['python_version']}", f"{overview['os']} {overview['architecture']}")

    def _poll_metrics(self):
        if not self._is_active:
            return

        metrics = get_live_metrics()
        overview = get_system_overview()

        # Update CPU
        cpu_pct = metrics["cpu_percent"]
        self.cpu_card.update_value(
            f"{cpu_pct:.1f}%",
            subtitle=f"{overview['cpu_count_logical']} Cores Active",
            progress=cpu_pct / 100.0
        )

        # Update RAM
        ram_pct = metrics["ram_percent"]
        self.ram_card.update_value(
            f"{ram_pct:.1f}%",
            subtitle=f"{overview['ram_used_gb']} / {overview['ram_total_gb']} GB",
            progress=ram_pct / 100.0
        )

        # Update Disk
        disk_pct = metrics["disk_percent"]
        self.disk_card.update_value(
            f"{disk_pct:.1f}%",
            subtitle=f"{overview['disk_used_gb']} / {overview['disk_total_gb']} GB",
            progress=disk_pct / 100.0
        )

        # Schedule next poll in 2.5 seconds
        self._refresh_job = self.after(2500, self._poll_metrics)

    # ----------------------------------------------------
    # Demo Background Worker Execution
    # ----------------------------------------------------
    def _start_demo_task(self):
        if self.worker.is_running:
            self.show_toast("Busy", "Task is already executing.", level="warning")
            return

        self.start_task_btn.configure(state="disabled")
        self.task_pbar.set(0)
        self.task_status_lbl.configure(text="Processing...")

        def _work(context):
            for i in range(1, 101):
                context.check_cancelled()
                time.sleep(0.04)
                context.set_progress(i / 100.0, f"Step {i}%")
            return "Automation completed successfully!"

        def _on_progress(val, text):
            self.task_pbar.set(val)
            self.task_status_lbl.configure(text=text)

        def _on_success(res):
            self.task_status_lbl.configure(text="Done!")
            self.show_toast("Success", res, level="success")

        def _on_error(err, tb):
            self.task_status_lbl.configure(text="Failed")
            self.show_toast("Error", str(err), level="error")

        def _on_complete():
            self.start_task_btn.configure(state="normal")

        self.run_async(
            target=_work,
            on_progress=_on_progress,
            on_success=_on_success,
            on_error=_on_error,
            on_complete=_on_complete
        )
