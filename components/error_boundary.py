from __future__ import annotations
import tkinter as tk
import customtkinter as ctk
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from main import App


class ErrorBoundaryPage(ctk.CTkFrame):
    """
    Fallback UI displayed when a page fails to load, import, or initialize.
    Prevents the entire application from crashing and provides diagnostic tools.
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App, page_id: str,
                 page_name: str, error_msg: str, traceback_str: str):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.page_id = page_id
        self.page_name = page_name
        self.error_msg = error_msg
        self.traceback_str = traceback_str

        self._build_ui()

    def _build_ui(self):
        container = ctk.CTkFrame(
            self,
            fg_color=("gray92", "gray17"),
            corner_radius=16,
            border_width=1,
            border_color=("#ff7b72", "#da3633")
        )
        container.pack(fill="both", expand=True, padx=24, pady=24)

        # Header Badge
        header_badge = ctk.CTkFrame(container, fg_color=("#ffebe9", "#3b1718"), corner_radius=8)
        header_badge.pack(fill="x", padx=20, pady=(20, 10))

        err_title = ctk.CTkLabel(
            header_badge,
            text=f"⚠️ Failed to load page: '{self.page_name}' ({self.page_id}.py)",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("#cf222e", "#ff7b72"),
            anchor="w"
        )
        err_title.pack(side="left", padx=16, pady=12)

        # Explanation
        desc_lbl = ctk.CTkLabel(
            container,
            text="An unhandled exception occurred while initializing this page module.\n"
                 "The rest of your application remains unaffected. You can fix the code in the file and reload.",
            font=ctk.CTkFont(size=13),
            text_color=("gray40", "gray70"),
            justify="left",
            anchor="w"
        )
        desc_lbl.pack(anchor="w", padx=20, pady=(0, 10))

        # Traceback Textbox
        tb_frame = ctk.CTkFrame(container, fg_color=("gray85", "gray12"), corner_radius=8)
        tb_frame.pack(fill="both", expand=True, padx=20, pady=10)

        tb_header = ctk.CTkLabel(
            tb_frame,
            text=f"Error: {self.error_msg}",
            font=ctk.CTkFont(family="Courier", size=12, weight="bold"),
            text_color=("#cf222e", "#ff7b72"),
            anchor="w"
        )
        tb_header.pack(anchor="w", padx=12, pady=(10, 4))

        self.tb_box = ctk.CTkTextbox(
            tb_frame,
            font=ctk.CTkFont(family="Courier", size=11),
            fg_color="transparent",
            wrap="none"
        )
        self.tb_box.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.tb_box.insert("1.0", self.traceback_str)
        self.tb_box.configure(state="disabled")

        # Action Buttons
        btn_bar = ctk.CTkFrame(container, fg_color="transparent")
        btn_bar.pack(fill="x", padx=20, pady=(10, 20))

        reload_btn = ctk.CTkButton(
            btn_bar,
            text="🔄 Reload Page",
            command=self._on_reload_clicked,
            fg_color=("#1f883d", "#238636"),
            hover_color=("#1a7f37", "#2ea043"),
            width=130
        )
        reload_btn.pack(side="left", padx=(0, 10))

        copy_btn = ctk.CTkButton(
            btn_bar,
            text="📋 Copy Traceback",
            command=self._on_copy_clicked,
            fg_color=("gray75", "gray25"),
            text_color=("black", "white"),
            hover_color=("gray65", "gray35"),
            width=140
        )
        copy_btn.pack(side="left")

    def _on_reload_clicked(self):
        self.app.reload_page(self.page_id)

    def _on_copy_clicked(self):
        try:
            self.clipboard_clear()
            self.clipboard_append(f"Error: {self.error_msg}\n\nTraceback:\n{self.traceback_str}")
            self.app.show_toast("Copied", "Traceback copied to clipboard", level="info")
        except Exception as e:
            self.app.show_toast("Copy Failed", str(e), level="error")

    def on_mount(self):
        pass

    def on_unmount(self):
        pass

    def on_theme_changed(self, mode: str, color_theme: str):
        pass
