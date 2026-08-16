from __future__ import annotations
from typing import TYPE_CHECKING, Dict, List
import customtkinter as ctk

if TYPE_CHECKING:
    from main import App
    from core.page_loader import PageDefinition


class Sidebar(ctk.CTkFrame):
    """
    Vertical left navigation sidebar.
    Displays app branding, categorized navigation tabs, appearance mode toggle,
    and color theme selector.
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(
            parent,
            width=230,
            corner_radius=0,
            fg_color=("gray95", "gray13")
        )
        self.app = app
        self.pack_propagate(False)
        self._buttons: Dict[str, ctk.CTkButton] = {}
        self._active_page_id: str = ""

        self._build_header()
        self._build_nav_container()
        self._build_footer()

    def _build_header(self):
        """Header with app branding and icon."""
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=16, pady=(18, 12))

        # Brand Title & Logo
        title_box = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_box.pack(fill="x")

        logo_lbl = ctk.CTkLabel(
            title_box,
            text="⚡ CTk Studio",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w"
        )
        logo_lbl.pack(anchor="w")

        sub_lbl = ctk.CTkLabel(
            title_box,
            text="Modular Automation Hub",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray60"),
            anchor="w"
        )
        sub_lbl.pack(anchor="w", pady=(1, 0))

        # Separator line
        sep = ctk.CTkFrame(self, height=1, fg_color=("gray85", "gray22"))
        sep.pack(fill="x", padx=12, pady=(6, 8))

    def _build_nav_container(self):
        """Scrollable area for navigation buttons grouped by category."""
        self.nav_scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            label_text=None
        )
        self.nav_scroll.pack(fill="both", expand=True, padx=8, pady=4)

    def update_navigation(self, page_defs: List[PageDefinition], active_id: str):
        """Populate or update navigation buttons based on discovered page definitions."""
        self._active_page_id = active_id

        # Clear existing buttons
        for widget in self.nav_scroll.winfo_children():
            widget.destroy()
        self._buttons.clear()

        # Group by category
        categories: Dict[str, List[PageDefinition]] = {}
        for p in page_defs:
            cat = p.category or "General"
            categories.setdefault(cat, []).append(p)

        for cat_name, items in categories.items():
            # Category Header
            cat_lbl = ctk.CTkLabel(
                self.nav_scroll,
                text=cat_name.upper(),
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=("gray50", "gray55"),
                anchor="w"
            )
            cat_lbl.pack(fill="x", padx=10, pady=(10, 4))

            # Page Buttons
            for p in items:
                btn_text = f" {p.icon}  {p.title}"
                is_active = (p.id == active_id)

                btn = ctk.CTkButton(
                    self.nav_scroll,
                    text=btn_text,
                    font=ctk.CTkFont(size=13, weight="bold" if is_active else "normal"),
                    anchor="w",
                    height=36,
                    corner_radius=8,
                    fg_color=("gray85", "gray25") if is_active else "transparent",
                    text_color=("black", "white") if is_active else ("gray30", "gray80"),
                    hover_color=("gray80", "gray22"),
                    command=lambda pid=p.id: self.app.navigate_to(pid)
                )
                btn.pack(fill="x", padx=4, pady=2)
                self._buttons[p.id] = btn

    def set_active(self, page_id: str):
        """Highlight active navigation button."""
        self._active_page_id = page_id
        for pid, btn in self._buttons.items():
            if pid == page_id:
                btn.configure(
                    fg_color=("gray85", "gray25"),
                    text_color=("black", "white"),
                    font=ctk.CTkFont(size=13, weight="bold")
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=("gray30", "gray80"),
                    font=ctk.CTkFont(size=13, weight="normal")
                )

    def _build_footer(self):
        """Bottom controls for Appearance Mode & Theme Color."""
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=12, pady=12, side="bottom")

        # Separator line
        sep = ctk.CTkFrame(footer, height=1, fg_color=("gray85", "gray22"))
        sep.pack(fill="x", pady=(0, 10))

        # Appearance Mode (Dark/Light/System)
        mode_lbl = ctk.CTkLabel(
            footer,
            text="Appearance Mode:",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray60"),
            anchor="w"
        )
        mode_lbl.pack(fill="x", padx=4, pady=(2, 2))

        self.mode_menu = ctk.CTkOptionMenu(
            footer,
            values=["System", "Dark", "Light"],
            command=self._on_mode_change,
            height=28,
            font=ctk.CTkFont(size=12)
        )
        self.mode_menu.set(self.app.config.appearance_mode)
        self.mode_menu.pack(fill="x", padx=4, pady=(0, 8))

        # Color Theme (blue / dark-blue / green)
        theme_lbl = ctk.CTkLabel(
            footer,
            text="Color Theme:",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray60"),
            anchor="w"
        )
        theme_lbl.pack(fill="x", padx=4, pady=(2, 2))

        self.theme_menu = ctk.CTkOptionMenu(
            footer,
            values=["blue", "dark-blue", "green"],
            command=self._on_theme_change,
            height=28,
            font=ctk.CTkFont(size=12)
        )
        self.theme_menu.set(self.app.config.color_theme)
        self.theme_menu.pack(fill="x", padx=4, pady=(0, 4))

    def _on_mode_change(self, mode: str):
        self.app.set_appearance_mode(mode)

    def _on_theme_change(self, theme: str):
        self.app.set_color_theme(theme)
