from __future__ import annotations
import random
import csv
import io
from pathlib import Path
from tkinter import filedialog
from typing import TYPE_CHECKING, List, Dict, Any, Optional
import customtkinter as ctk

from core.base_page import BasePage
from components.metric_card import MetricCard

try:
    from CTkTable import CTkTable
except ImportError:
    CTkTable = None

try:
    from CTkToolTip import CTkToolTip
except ImportError:
    CTkToolTip = None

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
    "title": "Analytics & Tables",
    "icon": "📈",
    "order": 9,
    "category": "Analytics",
    "description": "Interactive data tables with CTkTable, live filter queries, and embedded matplotlib charts."
}

DEPARTMENTS = ["Engineering", "DevOps", "Data Science", "Design", "Marketing", "Security"]
STATUSES = ["Active", "Completed", "Pending", "Delayed"]
NAMES = [
    "Alex Rivera", "Jordan Smith", "Morgan Lee", "Taylor Swift", "Chris Evans",
    "Sam Wilson", "Robin Wright", "Pat Miller", "Dana Scully", "Fox Mulder",
    "Casey Jones", "Riley Reid", "Jamie Fox", "Drew Barry", "Logan Roy"
]


def generate_sample_data(num_rows: int = 40) -> List[Dict[str, Any]]:
    """Generate synthetic business analytics records."""
    data = []
    for i in range(1, num_rows + 1):
        dept = random.choice(DEPARTMENTS)
        status = random.choice(STATUSES)
        budget = random.randint(15, 120) * 1000
        spent = int(budget * random.uniform(0.3, 1.15))
        progress = min(100, int((spent / budget) * 100))
        data.append({
            "id": f"PRJ-{1000 + i}",
            "name": f"Project {chr(65 + (i % 26))}{i}",
            "owner": random.choice(NAMES),
            "dept": dept,
            "budget": budget,
            "spent": spent,
            "status": status,
            "progress": progress
        })
    return data


class DataAnalyticsDashboardPage(BasePage):
    """
    Rich Data Analytics Dashboard showcasing CTkTable with interactive column sorting,
    filter criteria, metric aggregations, and embedded Matplotlib visual graphs.
    """

    COLUMNS = [
        ("id", "ID"),
        ("name", "Project Name"),
        ("owner", "Owner"),
        ("dept", "Department"),
        ("budget", "Budget"),
        ("spent", "Spent"),
        ("progress", "Progress"),
        ("status", "Status")
    ]

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self.raw_data = generate_sample_data(35)
        self.filtered_data = list(self.raw_data)
        self.sort_key: str = "id"
        self.sort_asc: bool = True
        self.table_widget: Optional[CTkTable] = None
        self.chart_canvas: Optional[FigureCanvasTkAgg] = None
        self.fig: Optional[Figure] = None

        self.create_header(
            title="Data Dashboard & Table Explorer",
            subtitle="Explore datasets with CTkTable (click headers to sort), multi-field filtering, and live charts"
        )
        self._build_ui()

    def _build_ui(self):
        main_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        # ==================== 1. TOP METRIC CARDS ====================
        kpi_row = ctk.CTkFrame(main_scroll, fg_color="transparent")
        kpi_row.pack(fill="x", pady=(0, 14))
        kpi_row.columnconfigure((0, 1, 2, 3), weight=1, uniform="kpis")

        self.kpi_total_projects = MetricCard(kpi_row, title="Total Projects", value="0", subtitle="Active in portfolio", icon="📂")
        self.kpi_total_projects.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        self.kpi_total_budget = MetricCard(kpi_row, title="Total Budget", value="$0", subtitle="Allocated funds", icon="💰")
        self.kpi_total_budget.grid(row=0, column=1, padx=4, sticky="nsew")

        self.kpi_avg_progress = MetricCard(kpi_row, title="Avg Completion", value="0%", subtitle="Team velocity", icon="🎯", has_progress=True)
        self.kpi_avg_progress.grid(row=0, column=2, padx=4, sticky="nsew")

        self.kpi_active_status = MetricCard(kpi_row, title="Active / On-Track", value="0", subtitle="Passing SLA", icon="✅")
        self.kpi_active_status.grid(row=0, column=3, padx=(6, 0), sticky="nsew")

        # ==================== 2. FILTER TOOLBAR ====================
        filter_card = self.create_card(main_scroll)
        filter_card.pack(fill="x", pady=(0, 14))

        f_inner = ctk.CTkFrame(filter_card, fg_color="transparent")
        f_inner.pack(fill="x", padx=16, pady=12)

        # Search box
        self.search_entry = ctk.CTkEntry(
            f_inner,
            placeholder_text="🔍 Search project name or owner...",
            width=220,
            height=28
        )
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda _: self._apply_filters())
        if CTkToolTip:
            CTkToolTip(self.search_entry, message="Live search across project names and owners")

        # Department Filter
        ctk.CTkLabel(f_inner, text="Dept:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4))
        self.dept_menu = ctk.CTkOptionMenu(
            f_inner,
            values=["All"] + DEPARTMENTS,
            width=130,
            height=28,
            command=lambda _: self._apply_filters()
        )
        self.dept_menu.set("All")
        self.dept_menu.pack(side="left", padx=(0, 10))

        # Status Filter
        ctk.CTkLabel(f_inner, text="Status:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4))
        self.status_menu = ctk.CTkOptionMenu(
            f_inner,
            values=["All"] + STATUSES,
            width=110,
            height=28,
            command=lambda _: self._apply_filters()
        )
        self.status_menu.set("All")
        self.status_menu.pack(side="left", padx=(0, 14))

        # Action Buttons (right side)
        rand_btn = ctk.CTkButton(
            f_inner,
            text="🎲 Re-Generate Data",
            font=ctk.CTkFont(size=11, weight="bold"),
            width=130,
            height=28,
            command=self._regenerate_data
        )
        rand_btn.pack(side="right", padx=(6, 0))
        if CTkToolTip:
            CTkToolTip(rand_btn, message="Generate new randomized synthetic dataset")

        export_btn = ctk.CTkButton(
            f_inner,
            text="📥 Export CSV",
            font=ctk.CTkFont(size=11),
            width=100,
            height=28,
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=self._export_csv
        )
        export_btn.pack(side="right")

        # ==================== 3. EMBEDDED MATPLOTLIB CHARTS ====================
        if HAS_MATPLOTLIB:
            charts_card = self.create_card(main_scroll)
            charts_card.pack(fill="x", pady=(0, 14))

            c_hdr = ctk.CTkFrame(charts_card, fg_color="transparent")
            c_hdr.pack(fill="x", padx=16, pady=(12, 6))

            ctk.CTkLabel(
                c_hdr,
                text="📊 Portfolio Analytics & Visual Distribution",
                font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w"
            ).pack(side="left")

            self.chart_container = ctk.CTkFrame(charts_card, fg_color="transparent")
            self.chart_container.pack(fill="both", expand=True, padx=14, pady=(0, 12))
            self._render_charts()

        # ==================== 4. CTKTABLE DATA GRID ====================
        table_card = self.create_card(main_scroll)
        table_card.pack(fill="both", expand=True, pady=(0, 14))

        t_hdr = ctk.CTkFrame(table_card, fg_color="transparent")
        t_hdr.pack(fill="x", padx=16, pady=(12, 8))

        self.table_count_lbl = ctk.CTkLabel(
            t_hdr,
            text="📋 Project Data Records (0 records)",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        self.table_count_lbl.pack(side="left")

        # Table scrollable container
        self.table_frame = ctk.CTkScrollableFrame(table_card, height=320, fg_color="transparent")
        self.table_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self._update_all()

    def on_theme_changed(self, mode: str, color_theme: str):
        if HAS_MATPLOTLIB:
            self._render_charts()

    def on_unmount(self):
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

    def _regenerate_data(self):
        self.raw_data = generate_sample_data(35)
        self._apply_filters()
        self.show_toast("Data Refreshed", "Generated new randomized analytics dataset!", level="info")

    def _apply_filters(self):
        q = self.search_entry.get().strip().lower()
        dept = self.dept_menu.get()
        status = self.status_menu.get()

        filtered = []
        for r in self.raw_data:
            if dept != "All" and r["dept"] != dept:
                continue
            if status != "All" and r["status"] != status:
                continue
            if q:
                blob = f"{r['id']} {r['name']} {r['owner']} {r['dept']}".lower()
                if q not in blob:
                    continue
            filtered.append(r)

        self.filtered_data = filtered
        self._update_all()

    def _update_all(self):
        self._update_kpi_cards()
        self._render_table()
        if HAS_MATPLOTLIB:
            self._render_charts()

    def _update_kpi_cards(self):
        total = len(self.filtered_data)
        total_budget = sum(r["budget"] for r in self.filtered_data)
        avg_prog = sum(r["progress"] for r in self.filtered_data) / total if total else 0
        active_count = sum(1 for r in self.filtered_data if r["status"] in ["Active", "Completed"])

        self.kpi_total_projects.update_value(str(total), subtitle=f"Showing {total}/{len(self.raw_data)}")
        self.kpi_total_budget.update_value(f"${total_budget:,.0f}")
        self.kpi_avg_progress.update_value(f"{avg_prog:.1f}%", progress=avg_prog / 100.0)
        self.kpi_active_status.update_value(str(active_count), subtitle=f"{int((active_count/total)*100) if total else 0}% Health")

    def _render_table(self):
        for w in self.table_frame.winfo_children():
            w.destroy()

        self.table_count_lbl.configure(text=f"📋 Project Data Records ({len(self.filtered_data)} rows)  •  Sorted by {self.sort_key.upper()} {'(▲ Asc)' if self.sort_asc else '(▼ Desc)'}")

        if not self.filtered_data:
            lbl = ctk.CTkLabel(self.table_frame, text="No matching records found.", font=ctk.CTkFont(size=13), text_color=("gray40", "gray60"))
            lbl.pack(pady=40)
            return

        # Headers with sorting indicator arrows
        headers = []
        for key, label in self.COLUMNS:
            if key == self.sort_key:
                arrow = "▲" if self.sort_asc else "▼"
                headers.append(f"{label} {arrow}")
            else:
                headers.append(f"{label} ⇅")

        table_values = [headers]

        for r in self.filtered_data:
            table_values.append([
                r["id"],
                r["name"],
                r["owner"],
                r["dept"],
                f"${r['budget']:,}",
                f"${r['spent']:,}",
                f"{r['progress']}%",
                r["status"]
            ])

        if CTkTable is not None:
            self.table_widget = CTkTable(
                master=self.table_frame,
                values=table_values,
                header_color=("gray80", "gray25"),
                colors=[("gray95", "gray18"), ("gray90", "gray22")],
                hover_color=("gray85", "gray28"),
                corner_radius=8,
                command=self._on_table_click
            )
            self.table_widget.pack(fill="both", expand=True)
        else:
            # Fallback table if CTkTable is missing
            for row_idx, row in enumerate(table_values):
                row_f = ctk.CTkFrame(self.table_frame, fg_color=("gray80", "gray25") if row_idx == 0 else ("gray92", "gray18"), height=30)
                row_f.pack(fill="x", pady=1)
                for col in row:
                    ctk.CTkLabel(row_f, text=str(col), width=110, anchor="w", font=ctk.CTkFont(weight="bold" if row_idx == 0 else "normal")).pack(side="left", padx=6)

    def _on_table_click(self, cell):
        # 1. Header Click -> Sort Column
        if cell["row"] == 0:
            col_idx = cell["column"]
            if 0 <= col_idx < len(self.COLUMNS):
                clicked_key, col_name = self.COLUMNS[col_idx]
                if self.sort_key == clicked_key:
                    self.sort_asc = not self.sort_asc
                else:
                    self.sort_key = clicked_key
                    self.sort_asc = True

                def _sort_val(x):
                    val = x.get(self.sort_key)
                    if isinstance(val, (int, float)):
                        return val
                    return str(val).lower()

                self.filtered_data.sort(key=_sort_val, reverse=not self.sort_asc)
                self.show_toast("Sorting", f"Sorted by {col_name} ({'Ascending ▲' if self.sort_asc else 'Descending ▼'})", level="info", duration_ms=2000)
                self._render_table()
            return

        # 2. Data Row Click -> Show Toast Details
        if cell["row"] > 0 and (cell["row"] - 1) < len(self.filtered_data):
            row_data = self.filtered_data[cell["row"] - 1]
            self.show_toast(
                "Selected Project",
                f"{row_data['name']} ({row_data['id']}) - {row_data['dept']} | Budget: ${row_data['budget']:,}",
                level="info"
            )

    def _render_charts(self):
        if not HAS_MATPLOTLIB:
            return

        for w in self.chart_container.winfo_children():
            w.destroy()

        # Determine theme background
        is_dark = ctk.get_appearance_mode() == "Dark"
        bg_color = "#1e1e1e" if is_dark else "#f3f3f3"
        text_color = "#e6edf3" if is_dark else "#24292f"
        grid_color = "#30363d" if is_dark else "#d0d7de"

        # Create 2 subplots (Bar chart for Department Budgets + Pie chart for Status Breakdown)
        fig = Figure(figsize=(9.5, 3.4), dpi=100, facecolor=bg_color)
        
        # 1. Subplot: Department Budgets
        ax1 = fig.add_subplot(121)
        ax1.set_facecolor(bg_color)

        dept_totals = {}
        for r in self.raw_data:
            dept_totals[r["dept"]] = dept_totals.get(r["dept"], 0) + (r["budget"] / 1000)

        depts = list(dept_totals.keys())
        budgets = [dept_totals[d] for d in depts]
        colors = ["#1f6feb", "#238636", "#8957e5", "#d29922", "#cf222e", "#388bfd"]

        self._bar_elements = []
        if depts:
            bars = ax1.bar(depts, budgets, color=colors[:len(depts)], width=0.55, edgecolor="none", picker=True)
            ax1.set_title("📊 Budget by Dept (Click bar to filter)", color=text_color, fontsize=11, fontweight="bold", pad=8)
            ax1.tick_params(colors=text_color, labelsize=8)
            ax1.set_xticks(range(len(depts)))
            ax1.set_xticklabels(depts, rotation=25, ha="right")
            ax1.grid(axis="y", linestyle="--", alpha=0.5, color=grid_color)
            for spine in ax1.spines.values():
                spine.set_color(grid_color)
            self._bar_elements = [(bar, depts[i], budgets[i]) for i, bar in enumerate(bars)]

        # 2. Subplot: Status Distribution (Donut Chart)
        ax2 = fig.add_subplot(122)
        ax2.set_facecolor(bg_color)

        status_counts = {}
        for r in self.raw_data:
            status_counts[r["status"]] = status_counts.get(r["status"], 0) + 1

        self._pie_elements = []
        if status_counts:
            s_labels = list(status_counts.keys())
            s_vals = list(status_counts.values())
            pie_colors = ["#238636", "#1f6feb", "#d29922", "#cf222e"]
            wedges, texts, autotexts = ax2.pie(
                s_vals,
                labels=s_labels,
                autopct="%1.0f%%",
                colors=pie_colors[:len(s_labels)],
                textprops=dict(color=text_color, fontsize=9),
                wedgeprops=dict(width=0.45, edgecolor=bg_color)
            )
            for w in wedges:
                w.set_picker(True)
            for at in autotexts:
                at.set_color("white")
                at.set_fontsize(8)
                at.set_weight("bold")
            ax2.set_title("🍩 Status Share (Click slice to filter)", color=text_color, fontsize=11, fontweight="bold", pad=8)
            self._pie_elements = [(wedges[i], s_labels[i], s_vals[i]) for i in range(len(wedges))]

        # Floating hover tooltip annotation
        self.annot = ax1.annotate(
            "", xy=(0, 0), xytext=(10, 15), textcoords="offset points",
            bbox=dict(boxstyle="round,pad=0.5", fc="#2d333b" if is_dark else "#ffffff", ec="#58a6ff", lw=1.5),
            color="#ffffff" if is_dark else "#000000",
            fontsize=9, fontweight="bold"
        )
        self.annot.set_visible(False)

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

        # Connect interactive mouse events
        canvas.mpl_connect("pick_event", self._on_chart_pick)
        canvas.mpl_connect("motion_notify_event", lambda event: self._on_chart_hover(event, ax1, fig, canvas))

        self.chart_canvas = canvas
        self.fig = fig

    def _on_chart_pick(self, event):
        # Check if a department bar was clicked
        if hasattr(event, "artist"):
            clicked_artist = event.artist
            # 1. Bar click
            for bar, dept, budget in self._bar_elements:
                if clicked_artist == bar:
                    self.dept_menu.set(dept)
                    self._apply_filters()
                    self.show_toast("Interactive Chart Filter", f"Filtered table to Department: '{dept}' (${budget:,.0f}k)", level="info")
                    return

            # 2. Pie wedge click
            for wedge, status, count in self._pie_elements:
                if clicked_artist == wedge:
                    self.status_menu.set(status)
                    self._apply_filters()
                    self.show_toast("Interactive Chart Filter", f"Filtered table to Status: '{status}' ({count} projects)", level="info")
                    return

    def _on_chart_hover(self, event, ax, fig, canvas):
        vis = self.annot.get_visible()
        if event.inaxes == ax and event.xdata is not None:
            for bar, dept, budget in self._bar_elements:
                contains, _ = bar.contains(event)
                if contains:
                    self.annot.xy = (bar.get_x() + bar.get_width() / 2, bar.get_height())
                    self.annot.set_text(f"{dept}\nBudget: ${budget:,.0f}k")
                    self.annot.set_visible(True)
                    canvas.draw_idle()
                    return

        if vis:
            self.annot.set_visible(False)
            canvas.draw_idle()

    def _export_csv(self):
        if not self.filtered_data:
            self.show_toast("No Data", "No data to export.", level="warning")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            initialfile="project_analytics_export.csv"
        )
        if file_path:
            try:
                keys = list(self.filtered_data[0].keys())
                with open(file_path, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=keys)
                    writer.writeheader()
                    writer.writerows(self.filtered_data)
                self.show_toast("Exported", f"Saved {len(self.filtered_data)} rows to CSV!", level="success")
            except Exception as e:
                self.show_toast("Export Failed", str(e), level="error")
