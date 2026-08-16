from __future__ import annotations
import tkinter as tk
from tkinter import filedialog
from typing import Optional, List, Tuple
import customtkinter as ctk


class LogConsole(ctk.CTkFrame):
    """
    Realtime scrolling log console with level filtering, auto-scroll,
    search, clipboard copy, and export capabilities.
    """

    def __init__(self, parent: ctk.CTkBaseClass, height: int = 220, title: str = "Execution Console"):
        super().__init__(
            parent,
            height=height,
            corner_radius=10,
            fg_color=("gray90", "gray15"),
            border_width=1,
            border_color=("gray80", "gray25")
        )
        self.pack_propagate(False)
        self._logs: List[Tuple[str, str, str]] = []  # (level, timestamp, message)
        self._autoscroll: bool = True

        self._build_header(title)
        self._build_textbox()

    def _build_header(self, title: str):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=12, pady=(8, 4))

        title_lbl = ctk.CTkLabel(
            header,
            text=f"💻 {title}",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        title_lbl.pack(side="left")

        # Action Buttons (right side)
        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")

        self.filter_menu = ctk.CTkOptionMenu(
            btn_frame,
            values=["ALL", "INFO", "WARNING", "ERROR"],
            command=self._apply_filter,
            width=90,
            height=24,
            font=ctk.CTkFont(size=11)
        )
        self.filter_menu.set("ALL")
        self.filter_menu.pack(side="left", padx=4)

        self.autoscroll_switch = ctk.CTkSwitch(
            btn_frame,
            text="Auto-scroll",
            command=self._toggle_autoscroll,
            font=ctk.CTkFont(size=11),
            width=80,
            height=20
        )
        self.autoscroll_switch.select()
        self.autoscroll_switch.pack(side="left", padx=4)

        copy_btn = ctk.CTkButton(
            btn_frame,
            text="📋 Copy",
            width=60,
            height=24,
            font=ctk.CTkFont(size=11),
            command=self.copy_all
        )
        copy_btn.pack(side="left", padx=2)

        clear_btn = ctk.CTkButton(
            btn_frame,
            text="🗑 Clear",
            width=60,
            height=24,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=self.clear
        )
        clear_btn.pack(side="left", padx=2)

    def _build_textbox(self):
        self.textbox = ctk.CTkTextbox(
            self,
            font=ctk.CTkFont(family="Courier", size=11),
            wrap="word",
            fg_color=("gray95", "gray11")
        )
        self.textbox.pack(fill="both", expand=True, padx=10, pady=(2, 10))
        self.textbox.configure(state="disabled")

    def append_log(self, message: str, level: str = "INFO", timestamp: Optional[str] = None):
        """Append a log line into console."""
        import datetime
        ts = timestamp or datetime.datetime.now().strftime("%H:%M:%S")
        self._logs.append((level.upper(), ts, message))

        # Check if matches current filter
        current_filter = self.filter_menu.get()
        if current_filter == "ALL" or current_filter == level.upper():
            self._render_line(level.upper(), ts, message)

    def _render_line(self, level: str, ts: str, message: str):
        self.textbox.configure(state="normal")
        icon = {"INFO": "ℹ️", "WARNING": "⚠️", "ERROR": "❌", "SUCCESS": "✅"}.get(level, "•")
        line = f"[{ts}] {icon} [{level}] {message}\n"
        self.textbox.insert("end", line)
        if self._autoscroll:
            self.textbox.see("end")
        self.textbox.configure(state="disabled")

    def _apply_filter(self, selected_filter: str):
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        for level, ts, msg in self._logs:
            if selected_filter == "ALL" or selected_filter == level:
                icon = {"INFO": "ℹ️", "WARNING": "⚠️", "ERROR": "❌", "SUCCESS": "✅"}.get(level, "•")
                self.textbox.insert("end", f"[{ts}] {icon} [{level}] {msg}\n")
        if self._autoscroll:
            self.textbox.see("end")
        self.textbox.configure(state="disabled")

    def _toggle_autoscroll(self):
        self._autoscroll = bool(self.autoscroll_switch.get())

    def clear(self):
        self._logs.clear()
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        self.textbox.configure(state="disabled")

    def copy_all(self):
        try:
            content = "\n".join(f"[{ts}] [{level}] {msg}" for level, ts, msg in self._logs)
            self.clipboard_clear()
            self.clipboard_append(content)
        except Exception:
            pass
