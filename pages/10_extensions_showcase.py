from __future__ import annotations
from typing import TYPE_CHECKING, Optional
import customtkinter as ctk

from core.base_page import BasePage

try:
    from CTkMessagebox import CTkMessagebox
except ImportError:
    CTkMessagebox = None

try:
    from CTkColorPicker import AskColor
except ImportError:
    AskColor = None

try:
    from CTkToolTip import CTkToolTip
except ImportError:
    CTkToolTip = None

try:
    from CTkTable import CTkTable
except ImportError:
    CTkTable = None

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "Ecosystem Extensions",
    "icon": "🧩",
    "order": 10,
    "category": "Showcase",
    "description": "Showcase of CTkTable, CTkMessagebox, CTkColorPicker, and CTkToolTip."
}


class ExtensionsShowcasePage(BasePage):
    """
    Comprehensive interactive playground for the Rich CustomTkinter Ecosystem Extensions:
    - CTkMessagebox (Modern Alert & Question Dialogs)
    - CTkColorPicker (Interactive Color Selection)
    - CTkToolTip (Hover Tooltips on any widget)
    - CTkTable (Interactive Spreadsheet & Data Grid)
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self.create_header(
            title="CustomTkinter Ecosystem Extensions",
            subtitle="Explore drop-in community libraries for modals, color pickers, tooltips, and interactive tables"
        )
        self._build_ui()

    def _build_ui(self):
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        container.columnconfigure(0, weight=3)
        container.columnconfigure(1, weight=2)
        container.rowconfigure(0, weight=1)

        # Left Scrollable Controls
        left_scroll = ctk.CTkScrollableFrame(container, fg_color="transparent")
        left_scroll.grid(row=0, column=0, padx=(0, 10), sticky="nsew")

        # ==================== 1. CTkMessagebox ====================
        card_msg = self.create_card(left_scroll)
        card_msg.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            card_msg,
            text="1. CTkMessagebox — Modern Dialogs & Popups",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(12, 6))

        msg_desc = ctk.CTkLabel(
            card_msg,
            text="Beautiful dialogs with native dark/light support, question prompts, and custom buttons.",
            font=ctk.CTkFont(size=12),
            text_color=("gray40", "gray65"),
            anchor="w"
        )
        msg_desc.pack(fill="x", padx=16, pady=(0, 10))

        btn_row_msg = ctk.CTkFrame(card_msg, fg_color="transparent")
        btn_row_msg.pack(fill="x", padx=16, pady=(0, 14))

        b_info = ctk.CTkButton(
            btn_row_msg,
            text="ℹ️ Info Dialog",
            width=100,
            command=self._demo_info_dialog
        )
        b_info.pack(side="left", padx=(0, 6))

        b_warn = ctk.CTkButton(
            btn_row_msg,
            text="⚠️ Warning",
            width=100,
            fg_color=("#9e6a03", "#d29922"),
            hover_color=("#825600", "#bb8009"),
            command=self._demo_warning_dialog
        )
        b_warn.pack(side="left", padx=6)

        b_err = ctk.CTkButton(
            btn_row_msg,
            text="❌ Error",
            width=90,
            fg_color=("#cf222e", "#da3633"),
            hover_color=("#a40e26", "#b62324"),
            command=self._demo_error_dialog
        )
        b_err.pack(side="left", padx=6)

        b_quest = ctk.CTkButton(
            btn_row_msg,
            text="❓ Question",
            width=100,
            fg_color=("#6f42c1", "#8957e5"),
            hover_color=("#5a32a3", "#7645d9"),
            command=self._demo_question_dialog
        )
        b_quest.pack(side="left", padx=6)

        # ==================== 2. CTkColorPicker ====================
        card_cp = self.create_card(left_scroll)
        card_cp.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            card_cp,
            text="2. CTkColorPicker — Interactive Color Palette",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(12, 6))

        cp_row = ctk.CTkFrame(card_cp, fg_color="transparent")
        cp_row.pack(fill="x", padx=16, pady=(0, 14))

        self.color_swatch = ctk.CTkFrame(
            cp_row,
            width=40,
            height=32,
            corner_radius=6,
            fg_color="#1f6feb"
        )
        self.color_swatch.pack(side="left", padx=(0, 10))

        self.color_hex_lbl = ctk.CTkLabel(
            cp_row,
            text="#1f6feb",
            font=ctk.CTkFont(family="Courier", size=13, weight="bold"),
            width=100,
            anchor="w"
        )
        self.color_hex_lbl.pack(side="left", padx=(0, 10))

        pick_btn = ctk.CTkButton(
            cp_row,
            text="🎨 Open Color Picker",
            width=160,
            command=self._demo_color_picker
        )
        pick_btn.pack(side="left")

        # ==================== 3. CTkToolTip ====================
        card_tt = self.create_card(left_scroll)
        card_tt.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            card_tt,
            text="3. CTkToolTip — Hover Tooltips & Badges",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(12, 6))

        tt_desc = ctk.CTkLabel(
            card_tt,
            text="Hover your cursor over the buttons below to see smooth popover tooltips with custom delays:",
            font=ctk.CTkFont(size=12),
            text_color=("gray40", "gray65"),
            anchor="w"
        )
        tt_desc.pack(fill="x", padx=16, pady=(0, 10))

        tt_row = ctk.CTkFrame(card_tt, fg_color="transparent")
        tt_row.pack(fill="x", padx=16, pady=(0, 14))

        tt_btn1 = ctk.CTkButton(tt_row, text="Hover Over Me 1", width=140)
        tt_btn1.pack(side="left", padx=(0, 10))

        tt_btn2 = ctk.CTkButton(tt_row, text="Hover Over Me 2", width=140, fg_color=("gray75", "gray28"), hover_color=("gray65", "gray38"))
        tt_btn2.pack(side="left", padx=(0, 10))

        tt_badge = ctk.CTkLabel(tt_row, text="💡 Hover Badge", fg_color=("gray85", "gray25"), corner_radius=6, padx=10, pady=4)
        tt_badge.pack(side="left")

        if CTkToolTip:
            CTkToolTip(tt_btn1, message="This is a fast responsive hover tooltip (CTkToolTip)!", delay=0.2)
            CTkToolTip(tt_btn2, message="Tooltips can have multi-line detailed instructions\nand support dark/light theme automatically!", delay=0.3)
            CTkToolTip(tt_badge, message="Attached directly to a CTkLabel!", delay=0.1)

        # ==================== 4. CTkTable Interactive Grid ====================
        card_tbl = self.create_card(left_scroll)
        card_tbl.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            card_tbl,
            text="4. CTkTable — Interactive Editable Grid",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        ).pack(fill="x", padx=16, pady=(12, 6))

        if CTkTable is not None:
            demo_table_values = [
                ["Item #", "Product Name", "Category", "Stock", "Price"],
                ["001", "MacBook Pro M3", "Hardware", "14", "$1,999"],
                ["002", "Mechanical Keyboard", "Peripherals", "42", "$149"],
                ["003", "4K Ultra-Wide Monitor", "Displays", "8", "$699"],
                ["004", "Wireless Mouse", "Peripherals", "65", "$79"]
            ]
            self.demo_table = CTkTable(
                master=card_tbl,
                values=demo_table_values,
                header_color=("gray80", "gray25"),
                colors=[("gray95", "gray18"), ("gray90", "gray22")],
                hover_color=("gray85", "gray28"),
                corner_radius=8,
                command=self._on_demo_table_click
            )
            self.demo_table.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        # ==================== RIGHT: SNIPPET VIEWER ====================
        snippet_card = self.create_card(container)
        snippet_card.grid(row=0, column=1, padx=(10, 0), sticky="nsew")

        s_hdr = ctk.CTkFrame(snippet_card, fg_color="transparent")
        s_hdr.pack(fill="x", padx=14, pady=(12, 6))

        self.snippet_title = ctk.CTkLabel(
            s_hdr,
            text="📝 Extension Snippet: CTkMessagebox",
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

        self._show_snippet(
            "CTkMessagebox",
            "from CTkMessagebox import CTkMessagebox\n\n"
            "# 1. Information Dialog\n"
            "CTkMessagebox(title='Notice', message='Operation completed successfully!', icon='info')\n\n"
            "# 2. Question Prompt with Yes/No response\n"
            "msg = CTkMessagebox(title='Confirm Exit', message='Do you want to save changes?',\n"
            "                    icon='question', option_1='Cancel', option_2='No', option_3='Yes')\n"
            "response = msg.get()\n"
            "if response == 'Yes':\n"
            "    save_changes()\n"
        )

    # ----------------------------------------------------
    # Dialog Handlers
    # ----------------------------------------------------
    def _demo_info_dialog(self):
        if CTkMessagebox:
            CTkMessagebox(
                title="Backup Success",
                message="Your automation snapshot was saved successfully to cloud storage.",
                icon="info"
            )
        self._show_snippet("CTkMessagebox Info", "from CTkMessagebox import CTkMessagebox\n\nCTkMessagebox(title='Info', message='Operation succeeded!', icon='info')")

    def _demo_warning_dialog(self):
        if CTkMessagebox:
            CTkMessagebox(
                title="Resource Warning",
                message="Disk space is below 10%. Please archive old log files.",
                icon="warning"
            )
        self._show_snippet("CTkMessagebox Warning", "from CTkMessagebox import CTkMessagebox\n\nCTkMessagebox(title='Warning', message='Low disk space!', icon='warning')")

    def _demo_error_dialog(self):
        if CTkMessagebox:
            CTkMessagebox(
                title="Connection Refused",
                message="Unable to reach endpoint https://api.prod.internal: Connection timed out after 5000ms.",
                icon="cancel"
            )
        self._show_snippet("CTkMessagebox Error", "from CTkMessagebox import CTkMessagebox\n\nCTkMessagebox(title='Error', message='Connection failed', icon='cancel')")

    def _demo_question_dialog(self):
        if CTkMessagebox:
            msg = CTkMessagebox(
                title="Confirm Task Execution",
                message="Do you want to start the batch database migration now?",
                icon="question",
                option_1="Cancel",
                option_2="No",
                option_3="Yes"
            )
            choice = msg.get()
            self.show_toast("Question Result", f"User selected: '{choice}'", level="info")

        self._show_snippet(
            "CTkMessagebox Question",
            "from CTkMessagebox import CTkMessagebox\n\n"
            "msg = CTkMessagebox(title='Confirm', message='Proceed with batch run?',\n"
            "                    icon='question', option_1='Cancel', option_2='No', option_3='Yes')\n"
            "response = msg.get()\n"
            "if response == 'Yes':\n"
            "    start_run()\n"
        )

    def _demo_color_picker(self):
        if AskColor:
            pick = AskColor()
            color = pick.get()
            if color:
                self.color_swatch.configure(fg_color=color)
                self.color_hex_lbl.configure(text=color)
                self.show_toast("Color Selected", f"Picked color: {color}", level="success")

        self._show_snippet(
            "CTkColorPicker",
            "from CTkColorPicker import AskColor\n\n"
            "# Opens modal color picker dialog\n"
            "pick = AskColor()\n"
            "selected_hex = pick.get()\n"
            "if selected_hex:\n"
            "    print('Selected:', selected_hex)\n"
        )

    def _on_demo_table_click(self, cell):
        self.show_toast("Table Clicked", f"Cell clicked at Row {cell['row']}, Col {cell['column']}: '{cell['value']}'", level="info")
        self._show_snippet(
            "CTkTable",
            "from CTkTable import CTkTable\n\n"
            "table_data = [\n"
            "    ['ID', 'Name', 'Role'],\n"
            "    ['1', 'Alice', 'Admin'],\n"
            "    ['2', 'Bob', 'Developer']\n"
            "]\n\n"
            "table = CTkTable(master=parent_frame, values=table_data, command=on_cell_click)\n"
            "table.pack(fill='both', expand=True)\n"
        )

    def _show_snippet(self, title: str, code: str):
        self.snippet_title.configure(text=f"📝 Snippet: {title}")
        self.snippet_box.delete("1.0", "end")
        self.snippet_box.insert("1.0", code)

    def _copy_snippet(self):
        val = self.snippet_box.get("1.0", "end-1c")
        if val:
            self.clipboard_clear()
            self.clipboard_append(val)
            self.show_toast("Copied", "Extension code snippet copied to clipboard", level="info")
