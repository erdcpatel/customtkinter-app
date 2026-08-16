from __future__ import annotations
import random
import time
import datetime
from collections import deque
from typing import TYPE_CHECKING, Optional, List
import customtkinter as ctk

from core.base_page import BasePage
from components.metric_card import MetricCard

try:
    import matplotlib
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "Live Telemetry Stream",
    "icon": "⚡",
    "order": 11,
    "category": "Analytics",
    "description": "Real-time streaming telemetry dashboard with live rolling charts, event ticker, and stress testing."
}


class LiveTelemetryStreamPage(BasePage):
    """
    Dynamic live streaming dashboard updating every X seconds.
    Features rolling real-time Matplotlib charts, live event stream ticker,
    and interactive traffic load simulation (Normal, Peak, Spike/Stress).
    """

    MAX_POINTS = 30

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self._is_streaming: bool = True
        self._is_mounted: bool = False
        self._timer_id: Optional[str] = None
        self._refresh_interval_ms: int = 1000  # Default 1.0 second
        self._traffic_mode: str = "Normal"     # Normal, Peak, Stress

        # Rolling history buffers
        self.time_labels: deque[str] = deque(maxlen=self.MAX_POINTS)
        self.throughput_data: deque[float] = deque(maxlen=self.MAX_POINTS)
        self.latency_data: deque[float] = deque(maxlen=self.MAX_POINTS)

        # Seed initial data
        now = time.time()
        for i in range(self.MAX_POINTS, 0, -1):
            t_str = datetime.datetime.fromtimestamp(now - i).strftime("%H:%M:%S")
            self.time_labels.append(t_str)
            self.throughput_data.append(random.uniform(20, 45))
            self.latency_data.append(random.uniform(30, 80))

        self.fig: Optional[Figure] = None
        self.chart_canvas: Optional[FigureCanvasTkAgg] = None

        self.create_header(
            title="Real-Time Streaming Telemetry",
            subtitle="Live-updating system metrics, rolling frequency graphs, and synthetic traffic simulation"
        )
        self._build_ui()

    def _build_ui(self):
        main_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        # ==================== 1. TOP STATS ROW ====================
        stats_row = ctk.CTkFrame(main_scroll, fg_color="transparent")
        stats_row.pack(fill="x", pady=(0, 14))
        stats_row.columnconfigure((0, 1, 2, 3), weight=1, uniform="stream_kpis")

        self.card_rps = MetricCard(stats_row, title="Throughput", value="0 req/s", subtitle="Realtime ingest", icon="⚡")
        self.card_rps.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        self.card_latency = MetricCard(stats_row, title="P95 Latency", value="0 ms", subtitle="Response time", icon="⏱️")
        self.card_latency.grid(row=0, column=1, padx=4, sticky="nsew")

        self.card_sessions = MetricCard(stats_row, title="Active Sessions", value="0", subtitle="WebSocket connections", icon="👥")
        self.card_sessions.grid(row=0, column=2, padx=4, sticky="nsew")

        self.card_error_rate = MetricCard(stats_row, title="Error Rate", value="0.0%", subtitle="HTTP 5xx errors", icon="🛡️", has_progress=True)
        self.card_error_rate.grid(row=0, column=3, padx=(6, 0), sticky="nsew")

        # ==================== 2. STREAM CONTROLS CARD ====================
        ctrl_card = self.create_card(main_scroll)
        ctrl_card.pack(fill="x", pady=(0, 14))

        ctrl_inner = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        ctrl_inner.pack(fill="x", padx=16, pady=12)

        # Play / Pause Stream Button
        self.stream_btn = ctk.CTkButton(
            ctrl_inner,
            text="⏸ Pause Stream",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=130,
            height=30,
            command=self._toggle_stream
        )
        self.stream_btn.pack(side="left", padx=(0, 12))

        # Live Pulse Badge
        self.pulse_badge = ctk.CTkLabel(
            ctrl_inner,
            text="● STREAMING",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("#1a7f37", "#3fb950"),
            fg_color=("#dafbe1", "#1a4627"),
            corner_radius=6,
            padx=8,
            pady=3
        )
        self.pulse_badge.pack(side="left", padx=(0, 16))

        # Refresh Interval Selector
        ctk.CTkLabel(ctrl_inner, text="Interval:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4))
        self.interval_menu = ctk.CTkOptionMenu(
            ctrl_inner,
            values=["500ms (Fast)", "1.0s (Normal)", "2.0s (Slow)", "5.0s (Relaxed)"],
            width=140,
            height=28,
            command=self._on_interval_change
        )
        self.interval_menu.set("1.0s (Normal)")
        self.interval_menu.pack(side="left", padx=(0, 16))

        # Load Simulation Mode (Normal, Peak, Spike/Stress)
        ctk.CTkLabel(ctrl_inner, text="Traffic Mode:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4))
        self.traffic_seg = ctk.CTkSegmentedButton(
            ctrl_inner,
            values=["Normal", "Peak Traffic", "🔥 Spike Stress"],
            command=self._on_traffic_mode_change
        )
        self.traffic_seg.set("Normal")
        self.traffic_seg.pack(side="left")

        # ==================== 3. REALTIME ROLLING MATPLOTLIB CHART ====================
        if HAS_MATPLOTLIB:
            chart_card = self.create_card(main_scroll)
            chart_card.pack(fill="x", pady=(0, 14))

            c_hdr = ctk.CTkFrame(chart_card, fg_color="transparent")
            c_hdr.pack(fill="x", padx=16, pady=(12, 4))

            ctk.CTkLabel(
                c_hdr,
                text="📈 Rolling Real-Time Telemetry (Last 30 Seconds)",
                font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w"
            ).pack(side="left")

            self.chart_container = ctk.CTkFrame(chart_card, fg_color="transparent")
            self.chart_container.pack(fill="both", expand=True, padx=14, pady=(0, 12))
            self._init_chart()

        # ==================== 4. LIVE EVENT STREAM TICKER ====================
        ticker_card = self.create_card(main_scroll)
        ticker_card.pack(fill="both", expand=True, pady=(0, 14))

        t_hdr = ctk.CTkFrame(ticker_card, fg_color="transparent")
        t_hdr.pack(fill="x", padx=16, pady=(12, 6))

        ctk.CTkLabel(
            t_hdr,
            text="📡 Live Event Stream Feed",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        ).pack(side="left")

        clear_feed_btn = ctk.CTkButton(
            t_hdr,
            text="Clear Feed",
            width=80,
            height=24,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=lambda: self.ticker_box.delete("1.0", "end")
        )
        clear_feed_btn.pack(side="right")

        self.ticker_box = ctk.CTkTextbox(
            ticker_card,
            height=180,
            font=ctk.CTkFont(family="Courier", size=11),
            fg_color=("gray95", "gray12")
        )
        self.ticker_box.pack(fill="both", expand=True, padx=16, pady=(0, 14))

    # ----------------------------------------------------
    # Lifecycle
    # ----------------------------------------------------
    def on_mount(self):
        self._is_mounted = True
        self._is_streaming = True
        self._schedule_tick()

    def on_unmount(self):
        self._is_mounted = False
        if self._timer_id:
            try:
                self.after_cancel(self._timer_id)
            except Exception:
                pass
            self._timer_id = None
        if self.chart_canvas:
            try:
                self.chart_canvas.get_tk_widget().destroy()
            except Exception:
                pass
            self.chart_canvas = None
        if self.fig:
            try:
                plt.close(self.fig)
            except Exception:
                pass
            self.fig = None
        super().on_unmount()

    def on_theme_changed(self, mode: str, color_theme: str):
        if HAS_MATPLOTLIB and self._is_mounted:
            self._init_chart()

    # ----------------------------------------------------
    # Stream Ticking Engine
    # ----------------------------------------------------
    def _schedule_tick(self):
        if not self._is_mounted or not self._is_streaming:
            return
        self._timer_id = self.after(self._refresh_interval_ms, self._on_stream_tick)

    def _on_stream_tick(self):
        if not self._is_mounted:
            return

        # 1. Calculate synthetic metrics based on active traffic mode
        now_ts = datetime.datetime.now().strftime("%H:%M:%S")
        if self._traffic_mode == "🔥 Spike Stress":
            rps = random.uniform(110, 180)
            latency = random.uniform(180, 390)
            sessions = random.randint(1800, 3400)
            err_rate = random.uniform(2.5, 8.5)
        elif self._traffic_mode == "Peak Traffic":
            rps = random.uniform(55, 95)
            latency = random.uniform(70, 140)
            sessions = random.randint(800, 1600)
            err_rate = random.uniform(0.2, 1.4)
        else:  # Normal
            rps = random.uniform(18, 42)
            latency = random.uniform(25, 65)
            sessions = random.randint(250, 650)
            err_rate = random.uniform(0.0, 0.4)

        # 2. Append to rolling buffers
        self.time_labels.append(now_ts)
        self.throughput_data.append(rps)
        self.latency_data.append(latency)

        # 3. Update KPI cards
        self.card_rps.update_value(f"{rps:.1f} req/s", subtitle=f"Ingest rate: {int(rps*60):,} rpm")
        self.card_latency.update_value(f"{latency:.0f} ms", subtitle="Avg roundtrip SLA")
        self.card_sessions.update_value(f"{sessions:,}", subtitle="Active clients connected")
        self.card_error_rate.update_value(f"{err_rate:.2f}%", subtitle="Healthy < 1.0%", progress=min(1.0, err_rate / 10.0))

        # 4. Trigger alert toast on stress spikes
        if self._traffic_mode == "🔥 Spike Stress" and err_rate > 5.0 and random.random() < 0.3:
            self.show_toast("High Error Spike Alert", f"Error rate surged to {err_rate:.1f}% ({rps:.0f} req/s)", level="error", duration_ms=2500)

        # 5. Append random live event to feed ticker
        self._append_stream_event(rps, latency, err_rate)

        # 6. Redraw rolling chart
        if HAS_MATPLOTLIB:
            self._update_chart()

        # Schedule next tick
        self._schedule_tick()

    def _append_stream_event(self, rps: float, latency: float, err_rate: float):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        event_types = [
            ("API", f"GET /v1/orders - 200 OK ({int(latency*0.8)}ms)"),
            ("AUTH", f"JWT token verified for user_id={random.randint(1000, 9999)}"),
            ("DB", f"Query executed in {random.randint(4, 25)}ms on replica-pool-3"),
            ("QUEUE", f"Worker batch processed {random.randint(10, 50)} messages"),
            ("PAYMENT", f"Stripe webhook handled charge.succeeded (${random.randint(20, 500)})")
        ]

        if err_rate > 3.0 or self._traffic_mode == "🔥 Spike Stress":
            event_types.append(("ALERT", f"High latency spike on worker-node-{random.randint(1, 8)}: {int(latency)}ms"))

        tag, msg = random.choice(event_types)
        icon = "🔴" if tag == "ALERT" else ("🟢" if tag == "PAYMENT" else "⚡")
        line = f"[{ts}] {icon} [{tag}] {msg}\n"

        self.ticker_box.insert("end", line)
        self.ticker_box.see("end")

    # ----------------------------------------------------
    # Matplotlib Live Rolling Graph
    # ----------------------------------------------------
    def _init_chart(self):
        for w in self.chart_container.winfo_children():
            w.destroy()

        is_dark = ctk.get_appearance_mode() == "Dark"
        bg_color = "#1e1e1e" if is_dark else "#f3f3f3"
        text_color = "#e6edf3" if is_dark else "#24292f"
        grid_color = "#30363d" if is_dark else "#d0d7de"

        fig = Figure(figsize=(9.5, 3.2), dpi=100, facecolor=bg_color)
        
        # Subplot 1: Throughput (RPS)
        ax1 = fig.add_subplot(121)
        ax1.set_facecolor(bg_color)
        ax1.set_title("⚡ Throughput (Requests / sec)", color=text_color, fontsize=11, fontweight="bold", pad=8)
        ax1.tick_params(colors=text_color, labelsize=8)
        ax1.grid(axis="both", linestyle="--", alpha=0.4, color=grid_color)
        for spine in ax1.spines.values():
            spine.set_color(grid_color)

        # Subplot 2: Latency (ms)
        ax2 = fig.add_subplot(122)
        ax2.set_facecolor(bg_color)
        ax2.set_title("⏱️ P95 Response Latency (ms)", color=text_color, fontsize=11, fontweight="bold", pad=8)
        ax2.tick_params(colors=text_color, labelsize=8)
        ax2.grid(axis="both", linestyle="--", alpha=0.4, color=grid_color)
        for spine in ax2.spines.values():
            spine.set_color(grid_color)

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

        self.fig = fig
        self.ax1 = ax1
        self.ax2 = ax2
        self.chart_canvas = canvas
        self._update_chart()

    def _update_chart(self):
        if not self.fig or not self.chart_canvas:
            return

        is_dark = ctk.get_appearance_mode() == "Dark"
        text_color = "#e6edf3" if is_dark else "#24292f"
        grid_color = "#30363d" if is_dark else "#d0d7de"

        x_indices = list(range(len(self.throughput_data)))
        times = list(self.time_labels)

        # 1. Update Throughput Plot
        self.ax1.cla()
        self.ax1.set_facecolor("#1e1e1e" if is_dark else "#f3f3f3")
        self.ax1.plot(x_indices, list(self.throughput_data), color="#2ea043", lw=2, marker="o", markersize=3)
        self.ax1.fill_between(x_indices, list(self.throughput_data), color="#2ea043", alpha=0.18)
        self.ax1.set_title("⚡ Throughput (Requests / sec)", color=text_color, fontsize=10, fontweight="bold", pad=6)
        self.ax1.tick_params(colors=text_color, labelsize=8)
        self.ax1.grid(axis="both", linestyle="--", alpha=0.4, color=grid_color)
        if len(times) >= 5:
            step = max(1, len(times) // 5)
            self.ax1.set_xticks(x_indices[::step])
            self.ax1.set_xticklabels(times[::step], rotation=20, ha="right")
        for spine in self.ax1.spines.values():
            spine.set_color(grid_color)

        # 2. Update Latency Plot
        self.ax2.cla()
        self.ax2.set_facecolor("#1e1e1e" if is_dark else "#f3f3f3")
        lat_color = "#da3633" if self._traffic_mode == "🔥 Spike Stress" else "#1f6feb"
        self.ax2.plot(x_indices, list(self.latency_data), color=lat_color, lw=2, marker="o", markersize=3)
        self.ax2.fill_between(x_indices, list(self.latency_data), color=lat_color, alpha=0.18)
        self.ax2.set_title("⏱️ P95 Response Latency (ms)", color=text_color, fontsize=10, fontweight="bold", pad=6)
        self.ax2.tick_params(colors=text_color, labelsize=8)
        self.ax2.grid(axis="both", linestyle="--", alpha=0.4, color=grid_color)
        if len(times) >= 5:
            step = max(1, len(times) // 5)
            self.ax2.set_xticks(x_indices[::step])
            self.ax2.set_xticklabels(times[::step], rotation=20, ha="right")
        for spine in self.ax2.spines.values():
            spine.set_color(grid_color)

        self.fig.tight_layout()
        self.chart_canvas.draw_idle()

    # ----------------------------------------------------
    # Control Handlers
    # ----------------------------------------------------
    def _toggle_stream(self):
        self._is_streaming = not self._is_streaming
        if self._is_streaming:
            self.stream_btn.configure(text="⏸ Pause Stream")
            self.pulse_badge.configure(text="● STREAMING", text_color=("#1a7f37", "#3fb950"), fg_color=("#dafbe1", "#1a4627"))
            self.show_toast("Stream Resumed", f"Telemetry polling active ({self._refresh_interval_ms}ms)", level="success", duration_ms=2000)
            self._schedule_tick()
        else:
            if self._timer_id:
                try:
                    self.after_cancel(self._timer_id)
                except Exception:
                    pass
                self._timer_id = None
            self.stream_btn.configure(text="▶ Resume Stream")
            self.pulse_badge.configure(text="⏸ PAUSED", text_color=("gray40", "gray70"), fg_color=("gray85", "gray25"))
            self.show_toast("Stream Paused", "Real-time telemetry ticker paused.", level="info", duration_ms=2000)

    def _on_interval_change(self, val: str):
        if "500ms" in val:
            self._refresh_interval_ms = 500
        elif "2.0s" in val:
            self._refresh_interval_ms = 2000
        elif "5.0s" in val:
            self._refresh_interval_ms = 5000
        else:
            self._refresh_interval_ms = 1000

        self.show_toast("Interval Updated", f"Refresh speed set to {val}", level="info", duration_ms=2000)

    def _on_traffic_mode_change(self, mode: str):
        self._traffic_mode = mode
        if mode == "🔥 Spike Stress":
            self.show_toast("Stress Test Active", "Simulating massive traffic spike with increased latency & errors!", level="warning")
        elif mode == "Peak Traffic":
            self.show_toast("Peak Mode", "Simulating high volume daytime peak load.", level="info")
        else:
            self.show_toast("Normal Mode", "Simulating regular steady-state operations.", level="success")
