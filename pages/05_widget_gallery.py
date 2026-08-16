from __future__ import annotations
from typing import TYPE_CHECKING
import customtkinter as ctk

from core.base_page import BasePage

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "Widget Gallery",
    "icon": "🎨",
    "order": 5,
    "category": "Showcase",
    "description": "Interactive showcase and code snippets for CustomTkinter UI components."
}


class WidgetGalleryPage(BasePage):
    """
    Comprehensive interactive playground displaying every core CustomTkinter widget
    along with copyable code snippets to help users learn and build new pages.
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self.create_header(
            title="CustomTkinter Widget Gallery",
            subtitle="Explore UI components, test interactive states, and view ready-to-use Python snippets"
        )
        self._build_ui()

    def _build_ui(self):
        # Split into widgets container (left/middle) and live snippet inspector (right)
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        container.columnconfigure(0, weight=3)
        container.columnconfigure(1, weight=2)
        container.rowconfigure(0, weight=1)

        # Left Scrollable Showcase
        showcase_scroll = ctk.CTkScrollableFrame(container, fg_color="transparent")
        showcase_scroll.grid(row=0, column=0, padx=(0, 10), sticky="nsew")

        # --- SECTION 1: Buttons & Segmented Controls ---
        card1 = self.create_card(showcase_scroll)
        card1.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(card1, text="1. Buttons & Segmented Controls", font=ctk.CTkFont(size=13, weight="bold"), anchor="w").pack(fill="x", padx=14, pady=(10, 6))

        row1 = ctk.CTkFrame(card1, fg_color="transparent")
        row1.pack(fill="x", padx=14, pady=(0, 12))

        btn1 = ctk.CTkButton(row1, text="Primary Button", command=lambda: self._show_snippet("CTkButton", 'btn = ctk.CTkButton(master, text="Primary", command=on_click)\nbtn.pack()'))
        btn1.pack(side="left", padx=(0, 6))

        btn2 = ctk.CTkButton(
            row1,
            text="Outline Style",
            fg_color="transparent",
            border_width=2,
            text_color=("black", "white"),
            command=lambda: self._show_snippet("CTkButton Outline", 'btn = ctk.CTkButton(master, text="Outline", fg_color="transparent", border_width=2)\nbtn.pack()')
        )
        btn2.pack(side="left", padx=6)

        seg_btn = ctk.CTkSegmentedButton(
            row1,
            values=["Day", "Week", "Month"],
            command=lambda val: self._show_snippet("CTkSegmentedButton", f'seg = ctk.CTkSegmentedButton(master, values=["Day", "Week", "Month"])\nseg.set("{val}")\nseg.pack()')
        )
        seg_btn.set("Week")
        seg_btn.pack(side="left", padx=6)

        # --- SECTION 2: Toggles & Inputs ---
        card2 = self.create_card(showcase_scroll)
        card2.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(card2, text="2. Switches, CheckBoxes & Radio Buttons", font=ctk.CTkFont(size=13, weight="bold"), anchor="w").pack(fill="x", padx=14, pady=(10, 6))

        row2 = ctk.CTkFrame(card2, fg_color="transparent")
        row2.pack(fill="x", padx=14, pady=(0, 12))

        sw = ctk.CTkSwitch(row2, text="Switch Toggle", command=lambda: self._show_snippet("CTkSwitch", 'switch = ctk.CTkSwitch(master, text="Enable Feature")\nswitch.pack()'))
        sw.select()
        sw.pack(side="left", padx=(0, 12))

        cb = ctk.CTkCheckBox(row2, text="CheckBox", command=lambda: self._show_snippet("CTkCheckBox", 'cb = ctk.CTkCheckBox(master, text="Remember Me")\ncb.pack()'))
        cb.select()
        cb.pack(side="left", padx=6)

        self.radio_var = ctk.IntVar(value=1)
        r1 = ctk.CTkRadioButton(row2, text="Option A", variable=self.radio_var, value=1, command=lambda: self._show_snippet("CTkRadioButton", 'r = ctk.CTkRadioButton(master, text="Option A", variable=var, value=1)\nr.pack()'))
        r1.pack(side="left", padx=6)

        r2 = ctk.CTkRadioButton(row2, text="Option B", variable=self.radio_var, value=2, command=lambda: self._show_snippet("CTkRadioButton", 'r = ctk.CTkRadioButton(master, text="Option B", variable=var, value=2)\nr.pack()'))
        r2.pack(side="left", padx=6)

        # --- SECTION 3: Sliders & Progress Bars ---
        card3 = self.create_card(showcase_scroll)
        card3.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(card3, text="3. Sliders & Progress Bars", font=ctk.CTkFont(size=13, weight="bold"), anchor="w").pack(fill="x", padx=14, pady=(10, 6))

        row3 = ctk.CTkFrame(card3, fg_color="transparent")
        row3.pack(fill="x", padx=14, pady=(0, 12))

        self.gal_slider = ctk.CTkSlider(
            row3,
            from_=0,
            to=100,
            command=self._on_slider_move,
            width=160
        )
        self.gal_slider.set(65)
        self.gal_slider.pack(side="left", padx=(0, 12))

        self.gal_pbar = ctk.CTkProgressBar(row3, width=160)
        self.gal_pbar.set(0.65)
        self.gal_pbar.pack(side="left", padx=(0, 12))

        self.gal_slider_lbl = ctk.CTkLabel(row3, text="65%", font=ctk.CTkFont(size=12, weight="bold"), width=40)
        self.gal_slider_lbl.pack(side="left")

        # --- SECTION 4: Menus, Dropdowns & Dialogs ---
        card4 = self.create_card(showcase_scroll)
        card4.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(card4, text="4. Dropdowns, Combos & Modal Dialogs", font=ctk.CTkFont(size=13, weight="bold"), anchor="w").pack(fill="x", padx=14, pady=(10, 6))

        row4 = ctk.CTkFrame(card4, fg_color="transparent")
        row4.pack(fill="x", padx=14, pady=(0, 12))

        opt_menu = ctk.CTkOptionMenu(
            row4,
            values=["Option 1", "Option 2", "Option 3"],
            width=120,
            command=lambda val: self._show_snippet("CTkOptionMenu", f'opt = ctk.CTkOptionMenu(master, values=["Option 1", "Option 2", "Option 3"])\nopt.set("{val}")\nopt.pack()')
        )
        opt_menu.pack(side="left", padx=(0, 8))

        combo = ctk.CTkComboBox(
            row4,
            values=["Apple", "Banana", "Orange", "Grape"],
            width=120,
            command=lambda val: self._show_snippet("CTkComboBox", f'combo = ctk.CTkComboBox(master, values=["Apple", "Banana", "Orange"])\ncombo.set("{val}")\ncombo.pack()')
        )
        combo.set("Banana")
        combo.pack(side="left", padx=8)

        dialog_btn = ctk.CTkButton(
            row4,
            text="💬 Modal Prompt Dialog",
            width=150,
            command=self._open_input_dialog
        )
        dialog_btn.pack(side="left", padx=8)

        # ==================== RIGHT: SNIPPET VIEWER ====================
        snippet_card = self.create_card(container)
        snippet_card.grid(row=0, column=1, padx=(10, 0), sticky="nsew")

        s_hdr = ctk.CTkFrame(snippet_card, fg_color="transparent")
        s_hdr.pack(fill="x", padx=14, pady=(12, 6))

        self.snippet_title = ctk.CTkLabel(
            s_hdr,
            text="📝 Code Snippet: CTkButton",
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        self.snippet_title.pack(side="left")

        copy_s_btn = ctk.CTkButton(
            s_hdr,
            text="📋 Copy Code",
            width=80,
            height=24,
            font=ctk.CTkFont(size=11),
            command=self._copy_snippet
        )
        copy_s_btn.pack(side="right")

        self.snippet_box = ctk.CTkTextbox(
            snippet_card,
            font=ctk.CTkFont(family="Courier", size=12),
            wrap="none"
        )
        self.snippet_box.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        # Initial Snippet
        self._show_snippet(
            "CTkButton",
            'import customtkinter as ctk\n\n'
            '# Standard primary action button\n'
            'def handle_click():\n'
            '    print("Button clicked!")\n\n'
            'button = ctk.CTkButton(\n'
            '    master=parent_frame,\n'
            '    text="Click Me",\n'
            '    command=handle_click,\n'
            '    corner_radius=8\n'
            ')\n'
            'button.pack(padx=20, pady=10)\n'
        )

    def _on_slider_move(self, val):
        pct = int(val)
        self.gal_pbar.set(val / 100.0)
        self.gal_slider_lbl.configure(text=f"{pct}%")
        self._show_snippet(
            "CTkSlider & CTkProgressBar",
            f'# Slider with matching progress bar\n'
            f'slider = ctk.CTkSlider(master, from_=0, to=100, command=on_slide)\n'
            f'slider.set({pct})\n'
            f'slider.pack()\n\n'
            f'pbar = ctk.CTkProgressBar(master)\n'
            f'pbar.set({val / 100.0:.2f})\n'
            f'pbar.pack()\n'
        )

    def _open_input_dialog(self):
        dialog = ctk.CTkInputDialog(text="Enter your automation job title:", title="Quick Prompt")
        res = dialog.get_input()
        if res:
            self.show_toast("Input Received", f"You entered: '{res}'", level="success")
        self._show_snippet(
            "CTkInputDialog",
            'dialog = ctk.CTkInputDialog(text="Enter job title:", title="Input")\n'
            'user_input = dialog.get_input()\n'
            'if user_input:\n'
            '    print("User entered:", user_input)\n'
        )

    def _show_snippet(self, title: str, code: str):
        self.snippet_title.configure(text=f"📝 Code Snippet: {title}")
        self.snippet_box.delete("1.0", "end")
        self.snippet_box.insert("1.0", code)

    def _copy_snippet(self):
        val = self.snippet_box.get("1.0", "end-1c")
        if val:
            self.clipboard_clear()
            self.clipboard_append(val)
            self.show_toast("Copied", "Snippet copied to clipboard", level="info")
