from __future__ import annotations
import tkinter as tk
import customtkinter as ctk
from typing import Optional


class ToastNotification(ctk.CTkFrame):
    """
    Floating animated toast alert positioned on top of the main window.
    Dismisses automatically after `duration_ms` or upon clicking close.
    """

    COLORS = {
        "info": {"border": ("#1f6feb", "#388bfd"), "icon": "ℹ️"},
        "success": {"border": ("#238636", "#2ea043"), "icon": "✅"},
        "warning": {"border": ("#9e6a03", "#bb8009"), "icon": "⚠️"},
        "error": {"border": ("#da3633", "#f85149"), "icon": "❌"}
    }

    def __init__(self, parent: ctk.CTkBaseClass, title: str, message: str,
                 level: str = "info", duration_ms: int = 3500):
        theme = self.COLORS.get(level, self.COLORS["info"])
        super().__init__(
            parent,
            fg_color=("gray95", "gray18"),
            border_width=2,
            border_color=theme["border"],
            corner_radius=10
        )
        self.duration_ms = duration_ms
        self._timer_id: Optional[str] = None

        # Content container
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=12, pady=10)

        # Icon + Title
        top_row = ctk.CTkFrame(inner, fg_color="transparent")
        top_row.pack(fill="x")

        icon_title = ctk.CTkLabel(
            top_row,
            text=f"{theme['icon']}  {title}",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        icon_title.pack(side="left", fill="x", expand=True)

        close_btn = ctk.CTkButton(
            top_row,
            text="✕",
            width=20,
            height=20,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="transparent",
            text_color=("gray40", "gray70"),
            hover_color=("gray85", "gray25"),
            command=self.dismiss
        )
        close_btn.pack(side="right")

        # Message
        if message:
            msg_lbl = ctk.CTkLabel(
                inner,
                text=message,
                font=ctk.CTkFont(size=12),
                text_color=("gray30", "gray80"),
                anchor="w",
                justify="left",
                wraplength=280
            )
            msg_lbl.pack(anchor="w", pady=(4, 0))

    def show(self, relx: float = 0.98, rely: float = 0.04):
        """Place and start auto-dismiss timer."""
        self.place(relx=relx, rely=rely, anchor="ne")
        self.lift()
        if self.duration_ms > 0:
            self._timer_id = self.after(self.duration_ms, self.dismiss)

    def dismiss(self):
        """Animate out and destroy."""
        if self._timer_id:
            try:
                self.after_cancel(self._timer_id)
            except Exception:
                pass
        self.destroy()
