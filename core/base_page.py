from __future__ import annotations
from typing import TYPE_CHECKING, Optional, Callable, Any
import customtkinter as ctk
from core.worker import BackgroundWorker

if TYPE_CHECKING:
    from main import App
    from core.config import AppConfig
    import logging


class BasePage(ctk.CTkFrame):
    """
    Base class that all dynamic pages in `pages/` inherit from.
    Provides standard lifecycle hooks, background worker helper,
    toast notifications, and shared app utilities.
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.config: AppConfig = app.config
        self.logger: logging.Logger = app.logger
        self.worker = BackgroundWorker(self)

    # ----------------------------------------------------
    # Lifecycle Hooks
    # ----------------------------------------------------
    def on_mount(self) -> None:
        """Called immediately after the page is displayed."""
        pass

    def on_unmount(self) -> None:
        """Called when navigating away from this page."""
        # Cancel any ongoing background worker tasks if running
        if self.worker.is_running:
            self.worker.cancel()

    def on_theme_changed(self, mode: str, color_theme: str) -> None:
        """Called when appearance mode or accent color theme is updated."""
        pass

    # ----------------------------------------------------
    # Helpers & UI Shortcuts
    # ----------------------------------------------------
    def show_toast(self, title: str, message: str, level: str = "info", duration_ms: int = 3500) -> None:
        """Display an animated toast alert notification in the top right."""
        self.app.show_toast(title, message, level=level, duration_ms=duration_ms)

    def navigate_to(self, page_id: str) -> None:
        """Navigate to another page by ID."""
        self.app.navigate_to(page_id)

    def run_async(self,
                  target: Callable[..., Any],
                  args: tuple = (),
                  kwargs: Optional[dict] = None,
                  on_progress: Optional[Callable[[float, str], None]] = None,
                  on_log: Optional[Callable[[str], None]] = None,
                  on_success: Optional[Callable[[Any], None]] = None,
                  on_error: Optional[Callable[[Exception, str], None]] = None,
                  on_complete: Optional[Callable[[], None]] = None):
        """Helper to run a task asynchronously without blocking UI."""
        return self.worker.run(
            target=target,
            args=args,
            kwargs=kwargs,
            on_progress=on_progress,
            on_log=on_log,
            on_success=on_success,
            on_error=on_error,
            on_complete=on_complete
        )

    def create_header(self, title: str, subtitle: Optional[str] = None) -> ctk.CTkFrame:
        """Creates a standardized page title header frame."""
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=24, pady=(20, 10))

        title_lbl = ctk.CTkLabel(
            header_frame,
            text=title,
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w"
        )
        title_lbl.pack(anchor="w")

        if subtitle:
            subtitle_lbl = ctk.CTkLabel(
                header_frame,
                text=subtitle,
                font=ctk.CTkFont(size=13),
                text_color=("gray50", "gray65"),
                anchor="w"
            )
            subtitle_lbl.pack(anchor="w", pady=(2, 0))

        return header_frame

    def create_card(self, parent: Optional[ctk.CTkBaseClass] = None, corner_radius: int = 12) -> ctk.CTkFrame:
        """Creates a modern rounded surface card container."""
        p = parent if parent is not None else self
        card = ctk.CTkFrame(
            p,
            corner_radius=corner_radius,
            fg_color=("gray92", "gray17"),
            border_width=1,
            border_color=("gray82", "gray24")
        )
        return card
