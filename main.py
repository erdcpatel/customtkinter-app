from __future__ import annotations
import os
import sys
from pathlib import Path
from typing import Optional, Dict

import customtkinter as ctk

from core.config import AppConfig
from core.logger import setup_logger
from core.page_loader import PageRegistry
from components.sidebar import Sidebar
from components.toast import ToastNotification
from core.base_page import BasePage


class App(ctk.CTk):
    """
    Main CustomTkinter Multi-Page Application Window.
    Coordinates sidebar navigation, dynamic page loading, configuration,
    and UI state persistence.
    """

    def __init__(self):
        super().__init__()

        # Paths
        self.base_dir = Path(__file__).parent
        self.pages_dir = self.base_dir / "pages"

        # Initialize Config & Logger
        self.config = AppConfig()
        self.logger = setup_logger(self.config.get("log_level", "INFO"))
        self.logger.info("Initializing CustomTkinter Studio Application...")

        # Setup CustomTkinter Theme & Mode
        ctk.set_appearance_mode(self.config.appearance_mode)
        ctk.set_default_color_theme(self.config.color_theme)

        # Configure Window
        self.title("CustomTkinter Studio — Automation Hub")
        self._setup_window_geometry()

        # Build Main UI Layout
        self._build_layout()

        # Initialize Page Plugin Registry
        self.page_registry = PageRegistry(self.pages_dir, self)
        self._current_page: Optional[BasePage] = None
        self._current_page_id: Optional[str] = None

        # Discover Pages & Build Navigation
        self.reload_all_pages(initial=True)

        # Setup Clean Exit Protocol
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_window_geometry(self):
        """Center and size the main application window."""
        w = self.config.get("window_width", 1180)
        h = self.config.get("window_height", 760)
        min_w = self.config.get("window_min_width", 900)
        min_h = self.config.get("window_min_height", 600)

        self.minsize(min_w, min_h)

        # Center on screen
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_layout(self):
        """Construct the horizontal layout: Sidebar on the left, Content on the right."""
        # Top-level main container
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True)

        # 1. Left Vertical Navigation Sidebar
        self.sidebar = Sidebar(self.main_container, self)
        self.sidebar.pack(side="left", fill="y")

        # 2. Right Dynamic Page Container
        self.content_container = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.content_container.pack(side="right", fill="both", expand=True)

    def reload_all_pages(self, initial: bool = False):
        """Scan pages directory and refresh navigation and active page."""
        page_defs = self.page_registry.discover_pages()
        self.logger.info(f"Discovered {len(page_defs)} page definitions in {self.pages_dir}")

        target_id = self.config.get("active_page", "01_dashboard")
        if not any(p.id == target_id for p in page_defs) and page_defs:
            target_id = page_defs[0].id

        self.sidebar.update_navigation(page_defs, target_id)

        if initial or self._current_page_id != target_id:
            self.navigate_to(target_id)
        else:
            self.reload_page(target_id)

    def navigate_to(self, page_id: str):
        """Navigate to a specific page by ID."""
        if self._current_page_id == page_id and self._current_page is not None:
            return

        self.logger.info(f"Navigating to page: '{page_id}'")

        # 1. Unmount & hide previous page
        if self._current_page is not None:
            try:
                self._current_page.on_unmount()
            except Exception as e:
                self.logger.error(f"Error unmounting '{self._current_page_id}': {e}")
            self._current_page.pack_forget()

        # 2. Get or instantiate new page
        new_page = self.page_registry.get_or_create_page(page_id, self.content_container)
        new_page.pack(fill="both", expand=True)

        # 3. Mount new page
        try:
            new_page.on_mount()
        except Exception as e:
            self.logger.error(f"Error mounting '{page_id}': {e}")

        self._current_page = new_page
        self._current_page_id = page_id
        self.sidebar.set_active(page_id)
        self.config.set("active_page", page_id)

    def reload_page(self, page_id: str):
        """Hot reload a single page file."""
        if self._current_page_id == page_id and self._current_page is not None:
            try:
                self._current_page.on_unmount()
            except Exception:
                pass
            self._current_page.pack_forget()

        new_page = self.page_registry.reload_page(page_id, self.content_container)

        if self._current_page_id == page_id:
            new_page.pack(fill="both", expand=True)
            try:
                new_page.on_mount()
            except Exception:
                pass
            self._current_page = new_page

    def show_toast(self, title: str, message: str, level: str = "info", duration_ms: int = 3500):
        """Show an animated in-app toast message in the top-right."""
        toast = ToastNotification(
            self,
            title=title,
            message=message,
            level=level,
            duration_ms=duration_ms
        )
        toast.show(relx=0.98, rely=0.04)

    def set_appearance_mode(self, mode: str):
        """Change light / dark / system mode."""
        ctk.set_appearance_mode(mode)
        self.config.appearance_mode = mode
        if self._current_page:
            self._current_page.on_theme_changed(mode, self.config.color_theme)

    def set_color_theme(self, theme: str):
        """Change color accent theme (blue / dark-blue / green). Note: requires app restart to re-skin all existing widgets."""
        self.config.color_theme = theme
        self.show_toast(
            "Theme Updated",
            f"Color theme changed to '{theme}'. Saved for this and future sessions.",
            level="info",
            duration_ms=4000
        )

    def _on_close(self):
        """Clean shutdown handler."""
        self.logger.info("Application closing...")
        if self._current_page:
            try:
                self._current_page.on_unmount()
            except Exception:
                pass
        self.config.save()
        self.destroy()


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
