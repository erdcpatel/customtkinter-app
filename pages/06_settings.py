from __future__ import annotations
from pathlib import Path
from tkinter import filedialog
from typing import TYPE_CHECKING
import customtkinter as ctk

from core.base_page import BasePage

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "Settings",
    "icon": "⚙️",
    "order": 6,
    "category": "General",
    "description": "App preferences, theme customizations, and dynamic page manager."
}


class SettingsPage(BasePage):
    """
    Application preferences, theme configuration, and page registry manager.
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self.create_header(
            title="Application Settings",
            subtitle="Configure theme aesthetics, default directories, and manage loaded pages"
        )
        self._build_ui()

    def _build_ui(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        # --- Card 1: Appearance & UI ---
        card1 = self.create_card(scroll)
        card1.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(card1, text="🎨 Appearance & Theme", font=ctk.CTkFont(size=14, weight="bold"), anchor="w").pack(fill="x", padx=16, pady=(14, 12))

        # Mode
        r1 = ctk.CTkFrame(card1, fg_color="transparent")
        r1.pack(fill="x", padx=16, pady=(0, 10))

        ctk.CTkLabel(r1, text="Appearance Mode:", font=ctk.CTkFont(size=12, weight="bold"), width=160, anchor="w").pack(side="left")

        self.mode_menu = ctk.CTkOptionMenu(
            r1,
            values=["System", "Dark", "Light"],
            command=self._on_mode_selected,
            width=180
        )
        self.mode_menu.set(self.config.appearance_mode)
        self.mode_menu.pack(side="left")

        # Color Theme
        r2 = ctk.CTkFrame(card1, fg_color="transparent")
        r2.pack(fill="x", padx=16, pady=(0, 16))

        ctk.CTkLabel(r2, text="Color Accent Theme:", font=ctk.CTkFont(size=12, weight="bold"), width=160, anchor="w").pack(side="left")

        self.theme_menu = ctk.CTkOptionMenu(
            r2,
            values=["blue", "dark-blue", "green"],
            command=self._on_theme_selected,
            width=180
        )
        self.theme_menu.set(self.config.color_theme)
        self.theme_menu.pack(side="left")

        # --- Card 2: General & File Defaults ---
        card2 = self.create_card(scroll)
        card2.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(card2, text="📁 General Preferences", font=ctk.CTkFont(size=14, weight="bold"), anchor="w").pack(fill="x", padx=16, pady=(14, 12))

        # Export Dir
        r3 = ctk.CTkFrame(card2, fg_color="transparent")
        r3.pack(fill="x", padx=16, pady=(0, 10))

        ctk.CTkLabel(r3, text="Default Output Folder:", font=ctk.CTkFont(size=12, weight="bold"), width=160, anchor="w").pack(side="left")

        self.export_entry = ctk.CTkEntry(r3, placeholder_text="Default folder path...")
        self.export_entry.insert(0, str(self.config.get("default_export_dir", str(Path.home() / "Downloads"))))
        self.export_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        browse_btn = ctk.CTkButton(r3, text="Browse...", width=90, command=self._browse_export)
        browse_btn.pack(side="left")

        # Log Level
        r4 = ctk.CTkFrame(card2, fg_color="transparent")
        r4.pack(fill="x", padx=16, pady=(0, 16))

        ctk.CTkLabel(r4, text="Application Log Level:", font=ctk.CTkFont(size=12, weight="bold"), width=160, anchor="w").pack(side="left")

        self.log_level_menu = ctk.CTkOptionMenu(
            r4,
            values=["DEBUG", "INFO", "WARNING", "ERROR"],
            command=self._on_log_level_selected,
            width=180
        )
        self.log_level_menu.set(self.config.get("log_level", "INFO"))
        self.log_level_menu.pack(side="left")

        # --- Card 3: Dynamic Page Plugin Manager ---
        card3 = self.create_card(scroll)
        card3.pack(fill="x", pady=(0, 16))

        p_header = ctk.CTkFrame(card3, fg_color="transparent")
        p_header.pack(fill="x", padx=16, pady=(14, 8))

        ctk.CTkLabel(p_header, text="🧩 Dynamic Page Registry", font=ctk.CTkFont(size=14, weight="bold"), anchor="w").pack(side="left")

        reload_all_btn = ctk.CTkButton(
            p_header,
            text="🔄 Reload All Pages",
            font=ctk.CTkFont(size=11, weight="bold"),
            width=140,
            height=26,
            command=self._reload_all
        )
        reload_all_btn.pack(side="right")

        desc_lbl = ctk.CTkLabel(
            card3,
            text="Any Python file added to the 'pages/' folder is auto-discovered. You can hot-reload without restarting the app.",
            font=ctk.CTkFont(size=12),
            text_color=("gray40", "gray65"),
            anchor="w"
        )
        desc_lbl.pack(fill="x", padx=16, pady=(0, 10))

        # Page List Container
        self.page_list_frame = ctk.CTkFrame(card3, fg_color="transparent")
        self.page_list_frame.pack(fill="x", padx=16, pady=(0, 16))

        self._render_page_list()

    def on_mount(self):
        self._render_page_list()

    def _render_page_list(self):
        for w in self.page_list_frame.winfo_children():
            w.destroy()

        page_defs = self.app.page_registry.definitions.values()
        for idx, p in enumerate(page_defs):
            row = ctk.CTkFrame(
                self.page_list_frame,
                fg_color=("gray88", "gray20"),
                corner_radius=8,
                height=40
            )
            row.pack(fill="x", pady=3)
            row.pack_propagate(False)

            icon_lbl = ctk.CTkLabel(row, text=f"{p.icon}  {p.title}", font=ctk.CTkFont(size=12, weight="bold"), width=180, anchor="w")
            icon_lbl.pack(side="left", padx=12)

            file_lbl = ctk.CTkLabel(row, text=f"pages/{p.id}.py", font=ctk.CTkFont(family="Courier", size=11), text_color=("gray50", "gray60"), anchor="w")
            file_lbl.pack(side="left", fill="x", expand=True, padx=8)

            # Status Badge
            if p.error:
                status_lbl = ctk.CTkLabel(row, text="❌ Error", font=ctk.CTkFont(size=11, weight="bold"), text_color=("#cf222e", "#ff7b72"), width=80)
            else:
                status_lbl = ctk.CTkLabel(row, text="✓ Active", font=ctk.CTkFont(size=11, weight="bold"), text_color=("#1a7f37", "#3fb950"), width=80)
            status_lbl.pack(side="right", padx=6)

            reload_btn = ctk.CTkButton(
                row,
                text="Reload",
                width=60,
                height=22,
                font=ctk.CTkFont(size=10),
                fg_color=("gray75", "gray28"),
                hover_color=("gray65", "gray38"),
                command=lambda pid=p.id: self._reload_single_page(pid)
            )
            reload_btn.pack(side="right", padx=6)

    def _on_mode_selected(self, mode: str):
        self.app.set_appearance_mode(mode)

    def _on_theme_selected(self, theme: str):
        self.app.set_color_theme(theme)

    def _browse_export(self):
        d = filedialog.askdirectory(initialdir=self.export_entry.get() or str(Path.home()))
        if d:
            self.export_entry.delete(0, "end")
            self.export_entry.insert(0, d)
            self.config.set("default_export_dir", d)
            self.show_toast("Saved", "Default output folder updated.", level="success")

    def _on_log_level_selected(self, lvl: str):
        self.config.set("log_level", lvl)
        self.show_toast("Log Level", f"Log level updated to {lvl}", level="info")

    def _reload_single_page(self, page_id: str):
        self.app.reload_page(page_id)
        self._render_page_list()
        self.show_toast("Reloaded", f"Page '{page_id}' reloaded.", level="info")

    def _reload_all(self):
        self.app.reload_all_pages()
        self._render_page_list()
        self.show_toast("Reloaded All", "All page plugins reloaded successfully.", level="success")
