from __future__ import annotations
import time
import datetime
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING, List, Dict, Any, Optional
import customtkinter as ctk

from core.base_page import BasePage
from components.metric_card import MetricCard

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "API Health Monitor",
    "icon": "🩺",
    "order": 8,
    "category": "Automation",
    "description": "Synthetic API uptime & health dashboard with custom response validation rules."
}


DEFAULT_MONITORS: List[Dict[str, Any]] = [
    {
        "id": "gh_api",
        "name": "GitHub Status API",
        "url": "https://www.githubstatus.com/api/v2/status.json",
        "method": "GET",
        "expected_status": 200,
        "max_latency_ms": 800,
        "body_contains": "status",
        "enabled": True
    },
    {
        "id": "jsonplaceholder",
        "name": "JSONPlaceholder Service",
        "url": "https://jsonplaceholder.typicode.com/posts/1",
        "method": "GET",
        "expected_status": 200,
        "max_latency_ms": 600,
        "body_contains": "userId",
        "enabled": True
    },
    {
        "id": "httpbin_ok",
        "name": "Core Auth Microservice (Simulated)",
        "url": "https://httpbin.org/status/200",
        "method": "GET",
        "expected_status": 200,
        "max_latency_ms": 500,
        "body_contains": "",
        "enabled": True
    },
    {
        "id": "httpbin_slow",
        "name": "Analytics Pipeline (Degraded Latency)",
        "url": "https://httpbin.org/delay/2",
        "method": "GET",
        "expected_status": 200,
        "max_latency_ms": 1000,
        "body_contains": "",
        "enabled": True
    },
    {
        "id": "httpbin_err500",
        "name": "Payment Gateway (Outage Demo)",
        "url": "https://httpbin.org/status/500",
        "method": "GET",
        "expected_status": 200,
        "max_latency_ms": 800,
        "body_contains": "",
        "enabled": True
    },
    {
        "id": "httpbin_err404",
        "name": "Legacy Webhook (Broken Route)",
        "url": "https://httpbin.org/status/404",
        "method": "GET",
        "expected_status": 200,
        "max_latency_ms": 800,
        "body_contains": "",
        "enabled": True
    }
]


class ApiHealthMonitorPage(BasePage):
    """
    Synthetic API health monitoring dashboard.
    Evaluates HTTP status code, latency thresholds, and payload content rules.
    Highlights failures and degraded services in high-contrast RED / AMBER alert states.
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self.monitors: List[Dict[str, Any]] = []
        self.results: Dict[str, Dict[str, Any]] = {}
        self._timer_id: Optional[str] = None
        self._is_active: bool = False

        self.create_header(
            title="API Health & Uptime Dashboard",
            subtitle="Automated synthetic health checks with custom SLA rules & failure alerts"
        )
        self._load_monitors_config()
        self._build_ui()

    def _load_monitors_config(self):
        saved = self.config.get("api_monitors")
        if saved and isinstance(saved, list) and len(saved) > 0:
            self.monitors = list(saved)
        else:
            self.monitors = list(DEFAULT_MONITORS)
            self.config.set("api_monitors", self.monitors)

    def _save_monitors_config(self):
        self.config.set("api_monitors", self.monitors)

    def _build_ui(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        # ==================== 1. TOP METRICS ROW ====================
        top_stats = ctk.CTkFrame(scroll, fg_color="transparent")
        top_stats.pack(fill="x", pady=(0, 16))
        top_stats.columnconfigure((0, 1, 2, 3), weight=1, uniform="stat_cards")

        self.card_total = MetricCard(top_stats, title="Total Monitored", value=str(len(self.monitors)), subtitle="Configured Endpoints", icon="📡")
        self.card_total.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        self.card_healthy = MetricCard(top_stats, title="Healthy APIs", value="0", subtitle="Passing all rules", icon="🟢")
        self.card_healthy.grid(row=0, column=1, padx=4, sticky="nsew")

        self.card_degraded = MetricCard(top_stats, title="Degraded / Slow", value="0", subtitle="Latency > SLA", icon="🟡")
        self.card_degraded.grid(row=0, column=2, padx=4, sticky="nsew")

        self.card_failed = MetricCard(top_stats, title="Failing APIs", value="0", subtitle="Errors / Outages", icon="🔴")
        self.card_failed.grid(row=0, column=3, padx=(6, 0), sticky="nsew")

        # ==================== 2. CONTROL TOOLBAR ====================
        ctrl_card = self.create_card(scroll)
        ctrl_card.pack(fill="x", pady=(0, 16))

        ctrl_inner = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        ctrl_inner.pack(fill="x", padx=16, pady=12)

        self.run_btn = ctk.CTkButton(
            ctrl_inner,
            text="⚡ Run Health Check Now",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=180,
            height=32,
            fg_color=("#1f883d", "#238636"),
            hover_color=("#1a7f37", "#2ea043"),
            command=self.run_checks
        )
        self.run_btn.pack(side="left", padx=(0, 12))

        self.auto_refresh_var = ctk.BooleanVar(value=True)
        self.auto_sw = ctk.CTkSwitch(
            ctrl_inner,
            text="Auto-poll every:",
            variable=self.auto_refresh_var,
            command=self._on_auto_toggle
        )
        self.auto_sw.pack(side="left", padx=(0, 6))

        self.interval_menu = ctk.CTkOptionMenu(
            ctrl_inner,
            values=["10s", "30s", "60s"],
            width=80,
            height=28
        )
        self.interval_menu.set("10s")
        self.interval_menu.pack(side="left", padx=(0, 16))

        # Add custom monitor button
        add_btn = ctk.CTkButton(
            ctrl_inner,
            text="➕ Add New API Rule",
            font=ctk.CTkFont(size=11, weight="bold"),
            width=150,
            height=30,
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=self._open_add_dialog
        )
        add_btn.pack(side="right")

        self.last_checked_lbl = ctk.CTkLabel(
            ctrl_inner,
            text="Last check: Never",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray60")
        )
        self.last_checked_lbl.pack(side="right", padx=14)

        # ==================== 3. API HEALTH CARDS CONTAINER ====================
        self.cards_container = ctk.CTkFrame(scroll, fg_color="transparent")
        self.cards_container.pack(fill="both", expand=True)

        self._render_monitors()

    # ----------------------------------------------------
    # Lifecycle
    # ----------------------------------------------------
    def on_mount(self):
        self._is_active = True
        # Immediate first check
        self.run_checks()

    def on_unmount(self):
        self._is_active = False
        if self._timer_id:
            try:
                self.after_cancel(self._timer_id)
            except Exception:
                pass
            self._timer_id = None
        super().on_unmount()

    def _on_auto_toggle(self):
        if self.auto_refresh_var.get():
            self._schedule_next_poll()
        else:
            if self._timer_id:
                try:
                    self.after_cancel(self._timer_id)
                except Exception:
                    pass
                self._timer_id = None

    def _schedule_next_poll(self):
        if not self._is_active or not self.auto_refresh_var.get():
            return
        
        interval_str = self.interval_menu.get().replace("s", "")
        delay_sec = int(interval_str) if interval_str.isdigit() else 10
        self._timer_id = self.after(delay_sec * 1000, self.run_checks)

    # ----------------------------------------------------
    # Health Checking Engine
    # ----------------------------------------------------
    def run_checks(self):
        if self.worker.is_running:
            return

        self.run_btn.configure(state="disabled", text="Checking...")

        monitors_to_check = [m for m in self.monitors if m.get("enabled", True)]

        def _worker(context):
            import requests
            results = {}

            def _check_one(m):
                res = {
                    "id": m["id"],
                    "status_code": None,
                    "latency_ms": 0,
                    "state": "FAILED",  # HEALTHY, DEGRADED, FAILED
                    "failures": [],
                    "timestamp": datetime.datetime.now().strftime("%H:%M:%S")
                }
                t0 = time.time()
                try:
                    resp = requests.request(
                        method=m.get("method", "GET"),
                        url=m["url"],
                        timeout=6
                    )
                    latency = int((time.time() - t0) * 1000)
                    res["status_code"] = resp.status_code
                    res["latency_ms"] = latency

                    # Rule 1: Status Code Check
                    exp_status = m.get("expected_status", 200)
                    if resp.status_code != exp_status:
                        res["failures"].append(f"HTTP Status mismatch (Expected {exp_status}, got {resp.status_code})")

                    # Rule 2: Body String Match
                    needle = m.get("body_contains", "").strip()
                    if needle and needle not in resp.text:
                        res["failures"].append(f"Response body missing expected text '{needle}'")

                    # Rule 3: Latency SLA Check
                    max_lat = m.get("max_latency_ms", 1000)
                    if latency > max_lat:
                        res["failures"].append(f"Latency {latency}ms exceeded SLA threshold {max_lat}ms")

                    # Decide State
                    if not res["failures"]:
                        res["state"] = "HEALTHY"
                    elif len(res["failures"]) == 1 and "Latency" in res["failures"][0]:
                        res["state"] = "DEGRADED"
                    else:
                        res["state"] = "FAILED"

                except Exception as e:
                    res["latency_ms"] = int((time.time() - t0) * 1000)
                    res["failures"].append(f"Connection Failed: {str(e)}")
                    res["state"] = "FAILED"

                return res

            with ThreadPoolExecutor(max_workers=6) as executor:
                futures = {executor.submit(_check_one, m): m["id"] for m in monitors_to_check}
                for f in futures:
                    context.check_cancelled()
                    res = f.result()
                    results[res["id"]] = res

            return results

        def _on_success(results_dict):
            self.results = results_dict
            self._update_kpi_cards()
            self._render_monitors()
            now_str = datetime.datetime.now().strftime("%H:%M:%S")
            self.last_checked_lbl.configure(text=f"Last check: {now_str}")

        def _on_error(err, tb):
            self.show_toast("Health Check Error", str(err), level="error")

        def _on_complete():
            self.run_btn.configure(state="normal", text="⚡ Run Health Check Now")
            self._schedule_next_poll()

        self.run_async(
            target=_worker,
            on_success=_on_success,
            on_error=_on_error,
            on_complete=_on_complete
        )

    def _update_kpi_cards(self):
        total = len(self.monitors)
        healthy = 0
        degraded = 0
        failed = 0

        for m in self.monitors:
            res = self.results.get(m["id"])
            if res:
                if res["state"] == "HEALTHY":
                    healthy += 1
                elif res["state"] == "DEGRADED":
                    degraded += 1
                else:
                    failed += 1

        self.card_total.update_value(str(total))
        self.card_healthy.update_value(str(healthy), subtitle=f"{int((healthy/total)*100) if total else 0}% Uptime")
        self.card_degraded.update_value(str(degraded), subtitle=f"SLA Violations")
        self.card_failed.update_value(str(failed), subtitle=f"Immediate action needed")

    # ----------------------------------------------------
    # UI Rendering
    # ----------------------------------------------------
    def _render_monitors(self):
        for w in self.cards_container.winfo_children():
            w.destroy()

        for m in self.monitors:
            res = self.results.get(m["id"], {})
            state = res.get("state", "UNKNOWN")

            # Determine colors based on state
            if state == "HEALTHY":
                border_color = ("#3fb950", "#238636")
                badge_bg = ("#dafbe1", "#1a4627")
                badge_txt = ("#1a7f37", "#3fb950")
                status_icon = "🟢 Healthy"
            elif state == "DEGRADED":
                border_color = ("#d29922", "#9e6a03")
                badge_bg = ("#fff8c5", "#4d3800")
                badge_txt = ("#9e6a03", "#d29922")
                status_icon = "🟡 Degraded (Slow)"
            elif state == "FAILED":
                # High contrast RED alert card
                border_color = ("#cf222e", "#da3633")
                badge_bg = ("#ffebe9", "#4c1c1f")
                badge_txt = ("#cf222e", "#f85149")
                status_icon = "🔴 FAILED"
            else:
                border_color = ("gray80", "gray25")
                badge_bg = ("gray85", "gray25")
                badge_txt = ("gray40", "gray70")
                status_icon = "⚪ Pending"

            # Outer Card
            card = ctk.CTkFrame(
                self.cards_container,
                corner_radius=12,
                fg_color=("gray95", "gray16") if state != "FAILED" else ("#fff5f5", "#241113"),
                border_width=2 if state == "FAILED" else 1,
                border_color=border_color
            )
            card.pack(fill="x", pady=5)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="x", padx=16, pady=12)

            # Row 1: Status Badge, Title, URL, Delete
            row1 = ctk.CTkFrame(inner, fg_color="transparent")
            row1.pack(fill="x")

            badge = ctk.CTkLabel(
                row1,
                text=status_icon,
                font=ctk.CTkFont(size=12, weight="bold"),
                fg_color=badge_bg,
                text_color=badge_txt,
                corner_radius=6,
                padx=8,
                pady=2
            )
            badge.pack(side="left", padx=(0, 10))

            title_lbl = ctk.CTkLabel(
                row1,
                text=m["name"],
                font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w"
            )
            title_lbl.pack(side="left")

            method_lbl = ctk.CTkLabel(
                row1,
                text=m.get("method", "GET"),
                font=ctk.CTkFont(size=10, weight="bold"),
                fg_color=("gray85", "gray25"),
                corner_radius=4,
                padx=5,
                pady=1
            )
            method_lbl.pack(side="left", padx=8)

            del_btn = ctk.CTkButton(
                row1,
                text="✕",
                width=24,
                height=24,
                fg_color="transparent",
                text_color=("gray40", "gray65"),
                hover_color=("gray85", "gray25"),
                command=lambda mid=m["id"]: self._delete_monitor(mid)
            )
            del_btn.pack(side="right")

            # Stats (Latency, Status Code)
            if res:
                stats_str = f"Status: {res.get('status_code') or 'ERR'}  •  Latency: {res.get('latency_ms')}ms"
                stat_lbl = ctk.CTkLabel(
                    row1,
                    text=stats_str,
                    font=ctk.CTkFont(family="Courier", size=12, weight="bold"),
                    text_color=("black", "white") if state == "HEALTHY" else badge_txt
                )
                stat_lbl.pack(side="right", padx=12)

            # Row 2: URL & Rule specs
            row2 = ctk.CTkFrame(inner, fg_color="transparent")
            row2.pack(fill="x", pady=(4, 0))

            url_lbl = ctk.CTkLabel(
                row2,
                text=f"🌐 {m['url']}",
                font=ctk.CTkFont(size=11),
                text_color=("gray40", "gray65"),
                anchor="w"
            )
            url_lbl.pack(side="left")

            # Rules description
            rules_parts = [
                f"Expect {m.get('expected_status', 200)}",
                f"SLA < {m.get('max_latency_ms', 1000)}ms"
            ]
            if m.get("body_contains"):
                rules_parts.append(f"Contains '{m['body_contains']}'")

            rule_lbl = ctk.CTkLabel(
                row2,
                text=f"Rules: {' | '.join(rules_parts)}",
                font=ctk.CTkFont(size=11),
                text_color=("gray50", "gray55"),
                anchor="e"
            )
            rule_lbl.pack(side="right")

            # Row 3: Failure Alert Banner (If Failed or Degraded)
            if res and res.get("failures"):
                err_box = ctk.CTkFrame(
                    inner,
                    fg_color=("#ffebe9", "#3b1718"),
                    corner_radius=6,
                    border_width=1,
                    border_color=("#ff8182", "#cf222e")
                )
                err_box.pack(fill="x", pady=(8, 0))

                for f in res["failures"]:
                    f_lbl = ctk.CTkLabel(
                        err_box,
                        text=f"⚠️ Alert: {f}",
                        font=ctk.CTkFont(size=11, weight="bold"),
                        text_color=("#cf222e", "#ff7b72"),
                        anchor="w"
                    )
                    f_lbl.pack(fill="x", padx=10, pady=3)

    def _delete_monitor(self, monitor_id: str):
        self.monitors = [m for m in self.monitors if m["id"] != monitor_id]
        if monitor_id in self.results:
            del self.results[monitor_id]
        self._save_monitors_config()
        self._update_kpi_cards()
        self._render_monitors()
        self.show_toast("Deleted", "API monitor removed.", level="info")

    # ----------------------------------------------------
    # Modal to Add New API Monitor
    # ----------------------------------------------------
    def _open_add_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add New API Health Rule")
        dialog.geometry("520x440")
        dialog.resizable(False, False)
        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        # Header
        hdr = ctk.CTkLabel(dialog, text="Configure API Health Check", font=ctk.CTkFont(size=16, weight="bold"))
        hdr.pack(pady=(16, 12), padx=20, anchor="w")

        # Form Fields
        f_name = ctk.CTkEntry(dialog, placeholder_text="Service Name (e.g. User Auth API)")
        f_name.pack(fill="x", padx=20, pady=6)

        f_url = ctk.CTkEntry(dialog, placeholder_text="Endpoint URL (e.g. https://api.example.com/health)")
        f_url.pack(fill="x", padx=20, pady=6)

        row_meta = ctk.CTkFrame(dialog, fg_color="transparent")
        row_meta.pack(fill="x", padx=20, pady=6)

        f_status = ctk.CTkEntry(row_meta, placeholder_text="Expected Status (e.g. 200)", width=170)
        f_status.insert(0, "200")
        f_status.pack(side="left", padx=(0, 10))

        f_sla = ctk.CTkEntry(row_meta, placeholder_text="Max Latency ms (e.g. 500)", width=170)
        f_sla.insert(0, "800")
        f_sla.pack(side="left")

        f_body = ctk.CTkEntry(dialog, placeholder_text="Expected substring in body (Optional, e.g. 'ok')")
        f_body.pack(fill="x", padx=20, pady=6)

        def _submit():
            name = f_name.get().strip()
            url = f_url.get().strip()
            status_val = f_status.get().strip()
            sla_val = f_sla.get().strip()
            body_val = f_body.get().strip()

            if not name or not url:
                self.show_toast("Validation", "Name and URL are required!", level="warning")
                return

            new_monitor = {
                "id": f"mon_{int(time.time()*1000)}",
                "name": name,
                "url": url,
                "method": "GET",
                "expected_status": int(status_val) if status_val.isdigit() else 200,
                "max_latency_ms": int(sla_val) if sla_val.isdigit() else 800,
                "body_contains": body_val,
                "enabled": True
            }

            self.monitors.append(new_monitor)
            self._save_monitors_config()
            dialog.destroy()
            self.show_toast("Monitor Added", f"Added '{name}' to health dashboard!", level="success")
            self.run_checks()

        btn_row = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_row.pack(fill="x", padx=20, pady=(20, 16))

        save_btn = ctk.CTkButton(
            btn_row,
            text="Save & Start Monitor",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=("#1f883d", "#238636"),
            hover_color=("#1a7f37", "#2ea043"),
            command=_submit
        )
        save_btn.pack(side="right", padx=(6, 0))

        cancel_btn = ctk.CTkButton(
            btn_row,
            text="Cancel",
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=dialog.destroy
        )
        cancel_btn.pack(side="right")
