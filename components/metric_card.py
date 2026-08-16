from __future__ import annotations
from typing import Optional
import customtkinter as ctk


class MetricCard(ctk.CTkFrame):
    """
    Card widget for displaying key numerical metrics, statistics, and progress indicators.
    """

    def __init__(self, parent: ctk.CTkBaseClass, title: str,
                 value: str = "-",
                 subtitle: Optional[str] = None,
                 icon: str = "📊",
                 has_progress: bool = False,
                 width: int = 200,
                 height: int = 120):
        super().__init__(
            parent,
            width=width,
            height=height,
            corner_radius=12,
            fg_color=("gray92", "gray17"),
            border_width=1,
            border_color=("gray82", "gray24")
        )
        self.pack_propagate(False)

        # Header: Icon & Title
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=14, pady=(12, 4))

        self.title_lbl = ctk.CTkLabel(
            top_frame,
            text=f"{icon}  {title}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("gray40", "gray65"),
            anchor="w"
        )
        self.title_lbl.pack(side="left")

        # Big Value Display
        self.value_lbl = ctk.CTkLabel(
            self,
            text=value,
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w"
        )
        self.value_lbl.pack(fill="x", padx=14, pady=(2, 2))

        # Optional Progress Bar
        self.progress_bar: Optional[ctk.CTkProgressBar] = None
        if has_progress:
            self.progress_bar = ctk.CTkProgressBar(self, height=6)
            self.progress_bar.set(0)
            self.progress_bar.pack(fill="x", padx=14, pady=(4, 2))

        # Subtitle / Details
        self.subtitle_lbl: Optional[ctk.CTkLabel] = None
        if subtitle:
            self.subtitle_lbl = ctk.CTkLabel(
                self,
                text=subtitle,
                font=ctk.CTkFont(size=11),
                text_color=("gray50", "gray55"),
                anchor="w"
            )
            self.subtitle_lbl.pack(fill="x", padx=14, pady=(2, 6))

    def update_value(self, value: str, subtitle: Optional[str] = None, progress: Optional[float] = None):
        """Update displayed card metric values."""
        self.value_lbl.configure(text=value)
        if subtitle is not None and self.subtitle_lbl is not None:
            self.subtitle_lbl.configure(text=subtitle)
        if progress is not None and self.progress_bar is not None:
            self.progress_bar.set(max(0.0, min(1.0, progress)))
