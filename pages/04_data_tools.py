from __future__ import annotations
import re
import csv
import io
import json
import base64
import urllib.parse
from typing import TYPE_CHECKING
import customtkinter as ctk

from core.base_page import BasePage
from utils.formatters import to_snake_case, to_camel_case, to_kebab_case

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "Data & Text Tools",
    "icon": "🔤",
    "order": 4,
    "category": "Tools",
    "description": "Text case converters, regex sandbox, and JSON / CSV data transformers."
}


class DataToolsPage(BasePage):
    """
    Multi-utility page containing text manipulation, regex matcher, and data format converter.
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self.create_header(
            title="Data & Text Tools",
            subtitle="Batch string transforms, live regular expression testing, and data conversion"
        )
        self._build_ui()

    def _build_ui(self):
        # Tabs for utilities
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        self.tab_text = self.tabs.add("Text & Case Transformers")
        self.tab_regex = self.tabs.add("Regex Live Sandbox")
        self.tab_data = self.tabs.add("CSV ↔ JSON Converter")

        self._build_text_tab()
        self._build_regex_tab()
        self._build_data_tab()

    # ----------------------------------------------------
    # TAB 1: TEXT & CASE TRANSFORMERS
    # ----------------------------------------------------
    def _build_text_tab(self):
        parent = self.tab_text

        card = self.create_card(parent)
        card.pack(fill="both", expand=True, padx=8, pady=8)

        # Top Button Bar with transform actions
        btn_bar = ctk.CTkFrame(card, fg_color="transparent")
        btn_bar.pack(fill="x", padx=14, pady=(12, 8))

        actions = [
            ("camelCase", lambda: self._transform_text(to_camel_case)),
            ("snake_case", lambda: self._transform_text(to_snake_case)),
            ("kebab-case", lambda: self._transform_text(to_kebab_case)),
            ("UPPERCASE", lambda: self._transform_text(lambda t: t.upper())),
            ("lowercase", lambda: self._transform_text(lambda t: t.lower())),
            ("Title Case", lambda: self._transform_text(lambda t: t.title())),
            ("Base64 Enc", self._base64_encode),
            ("Base64 Dec", self._base64_decode),
            ("URL Enc", lambda: self._transform_text(urllib.parse.quote)),
            ("URL Dec", lambda: self._transform_text(urllib.parse.unquote)),
        ]

        for idx, (label, cmd) in enumerate(actions):
            b = ctk.CTkButton(
                btn_bar,
                text=label,
                command=cmd,
                height=26,
                font=ctk.CTkFont(size=11),
                width=80
            )
            b.grid(row=idx // 5, column=idx % 5, padx=3, pady=3, sticky="ew")
            btn_bar.columnconfigure(idx % 5, weight=1)

        # Input & Output boxes
        boxes_row = ctk.CTkFrame(card, fg_color="transparent")
        boxes_row.pack(fill="both", expand=True, padx=14, pady=(4, 14))
        boxes_row.columnconfigure((0, 1), weight=1)
        boxes_row.rowconfigure(0, weight=1)

        # Input box
        in_frame = ctk.CTkFrame(boxes_row, fg_color="transparent")
        in_frame.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        in_lbl = ctk.CTkLabel(in_frame, text="Input Text:", font=ctk.CTkFont(size=12, weight="bold"), anchor="w")
        in_lbl.pack(anchor="w", pady=(0, 4))

        self.text_in = ctk.CTkTextbox(in_frame, font=ctk.CTkFont(family="Courier", size=12))
        self.text_in.pack(fill="both", expand=True)
        self.text_in.insert("1.0", "custom tkinter multi page demo template application")

        # Output box
        out_frame = ctk.CTkFrame(boxes_row, fg_color="transparent")
        out_frame.grid(row=0, column=1, padx=(6, 0), sticky="nsew")

        out_lbl_bar = ctk.CTkFrame(out_frame, fg_color="transparent")
        out_lbl_bar.pack(fill="x", pady=(0, 4))

        out_lbl = ctk.CTkLabel(out_lbl_bar, text="Transformed Output:", font=ctk.CTkFont(size=12, weight="bold"), anchor="w")
        out_lbl.pack(side="left")

        copy_btn = ctk.CTkButton(
            out_lbl_bar,
            text="📋 Copy",
            width=60,
            height=20,
            font=ctk.CTkFont(size=11),
            command=self._copy_text_out
        )
        copy_btn.pack(side="right")

        self.text_out = ctk.CTkTextbox(out_frame, font=ctk.CTkFont(family="Courier", size=12))
        self.text_out.pack(fill="both", expand=True)

    def _transform_text(self, fn):
        raw = self.text_in.get("1.0", "end-1c")
        try:
            res = "\n".join(fn(line) if line.strip() else "" for line in raw.splitlines())
            self.text_out.delete("1.0", "end")
            self.text_out.insert("1.0", res)
        except Exception as e:
            self.show_toast("Transform Error", str(e), level="error")

    def _base64_encode(self):
        raw = self.text_in.get("1.0", "end-1c")
        res = base64.b64encode(raw.encode("utf-8")).decode("utf-8")
        self.text_out.delete("1.0", "end")
        self.text_out.insert("1.0", res)

    def _base64_decode(self):
        raw = self.text_in.get("1.0", "end-1c").strip()
        try:
            res = base64.b64decode(raw.encode("utf-8")).decode("utf-8", errors="replace")
            self.text_out.delete("1.0", "end")
            self.text_out.insert("1.0", res)
        except Exception as e:
            self.show_toast("Decode Error", str(e), level="error")

    def _copy_text_out(self):
        val = self.text_out.get("1.0", "end-1c")
        if val:
            self.clipboard_clear()
            self.clipboard_append(val)
            self.show_toast("Copied", "Text copied to clipboard", level="info")

    # ----------------------------------------------------
    # TAB 2: REGEX LIVE SANDBOX
    # ----------------------------------------------------
    def _build_regex_tab(self):
        parent = self.tab_regex

        card = self.create_card(parent)
        card.pack(fill="both", expand=True, padx=8, pady=8)

        # Pattern row
        pat_row = ctk.CTkFrame(card, fg_color="transparent")
        pat_row.pack(fill="x", padx=14, pady=(12, 8))

        pat_lbl = ctk.CTkLabel(pat_row, text="Pattern / Regex:", font=ctk.CTkFont(size=12, weight="bold"), width=110, anchor="w")
        pat_lbl.pack(side="left")

        self.regex_entry = ctk.CTkEntry(pat_row, placeholder_text="Enter regular expression, e.g. [a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}")
        self.regex_entry.insert(0, r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b")
        self.regex_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.regex_ignorecase = ctk.CTkCheckBox(pat_row, text="IgnoreCase (re.I)", font=ctk.CTkFont(size=11))
        self.regex_ignorecase.pack(side="left", padx=4)

        eval_btn = ctk.CTkButton(
            pat_row,
            text="⚡ Test Regex",
            width=100,
            command=self._eval_regex
        )
        eval_btn.pack(side="left", padx=(6, 0))

        # Test Text + Results
        split_row = ctk.CTkFrame(card, fg_color="transparent")
        split_row.pack(fill="both", expand=True, padx=14, pady=(4, 14))
        split_row.columnconfigure((0, 1), weight=1)
        split_row.rowconfigure(0, weight=1)

        # Input test text
        t_left = ctk.CTkFrame(split_row, fg_color="transparent")
        t_left.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        ctk.CTkLabel(t_left, text="Test Target Text:", font=ctk.CTkFont(size=12, weight="bold"), anchor="w").pack(anchor="w", pady=(0, 4))
        self.regex_target = ctk.CTkTextbox(t_left, font=ctk.CTkFont(family="Courier", size=12))
        self.regex_target.pack(fill="both", expand=True)
        self.regex_target.insert("1.0", (
            "Contact our support team at support@example.com or sales.dept@company.org.\n"
            "Invalid email: test@@bad..com\n"
            "Admin contact: devops_lead@antigravity.ai"
        ))

        # Matches output
        t_right = ctk.CTkFrame(split_row, fg_color="transparent")
        t_right.grid(row=0, column=1, padx=(6, 0), sticky="nsew")

        self.regex_status_lbl = ctk.CTkLabel(t_right, text="Matches Found: 0", font=ctk.CTkFont(size=12, weight="bold"), anchor="w")
        self.regex_status_lbl.pack(anchor="w", pady=(0, 4))

        self.regex_out = ctk.CTkTextbox(t_right, font=ctk.CTkFont(family="Courier", size=12))
        self.regex_out.pack(fill="both", expand=True)

    def _eval_regex(self):
        pat = self.regex_entry.get()
        target = self.regex_target.get("1.0", "end-1c")
        flags = re.IGNORECASE if self.regex_ignorecase.get() else 0

        try:
            matches = list(re.finditer(pat, target, flags=flags))
            self.regex_status_lbl.configure(text=f"Matches Found: {len(matches)}")
            self.regex_out.delete("1.0", "end")

            if not matches:
                self.regex_out.insert("1.0", "No matches found.")
                return

            lines = []
            for i, m in enumerate(matches, 1):
                span = m.span()
                lines.append(f"#{i} [{span[0]}:{span[1]}]: {m.group(0)}")
                if m.groups():
                    for gi, g in enumerate(m.groups(), 1):
                        lines.append(f"   Group {gi}: {g}")

            self.regex_out.insert("1.0", "\n".join(lines))
        except re.error as e:
            self.regex_status_lbl.configure(text="Regex Syntax Error")
            self.regex_out.delete("1.0", "end")
            self.regex_out.insert("1.0", f"Invalid Regular Expression:\n{e}")

    # ----------------------------------------------------
    # TAB 3: CSV ↔ JSON CONVERTER
    # ----------------------------------------------------
    def _build_data_tab(self):
        parent = self.tab_data

        card = self.create_card(parent)
        card.pack(fill="both", expand=True, padx=8, pady=8)

        # Top conversion bar
        top_bar = ctk.CTkFrame(card, fg_color="transparent")
        top_bar.pack(fill="x", padx=14, pady=(12, 8))

        c2j_btn = ctk.CTkButton(
            top_bar,
            text="CSV ➔ JSON",
            width=120,
            command=self._convert_csv_to_json
        )
        c2j_btn.pack(side="left", padx=(0, 8))

        j2c_btn = ctk.CTkButton(
            top_bar,
            text="JSON ➔ CSV",
            width=120,
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=self._convert_json_to_csv
        )
        j2c_btn.pack(side="left")

        # Split input and output
        split = ctk.CTkFrame(card, fg_color="transparent")
        split.pack(fill="both", expand=True, padx=14, pady=(4, 14))
        split.columnconfigure((0, 1), weight=1)
        split.rowconfigure(0, weight=1)

        # Left input
        d_left = ctk.CTkFrame(split, fg_color="transparent")
        d_left.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        ctk.CTkLabel(d_left, text="Source Data:", font=ctk.CTkFont(size=12, weight="bold"), anchor="w").pack(anchor="w", pady=(0, 4))
        self.data_in = ctk.CTkTextbox(d_left, font=ctk.CTkFont(family="Courier", size=12))
        self.data_in.pack(fill="both", expand=True)
        self.data_in.insert("1.0", (
            "id,name,role,department\n"
            "1,Alice Johnson,Lead Engineer,R&D\n"
            "2,Bob Smith,Automation Specialist,DevOps\n"
            "3,Charlie Davis,Product Designer,UX\n"
        ))

        # Right output
        d_right = ctk.CTkFrame(split, fg_color="transparent")
        d_right.grid(row=0, column=1, padx=(6, 0), sticky="nsew")

        r_top = ctk.CTkFrame(d_right, fg_color="transparent")
        r_top.pack(fill="x", pady=(0, 4))

        ctk.CTkLabel(r_top, text="Converted Output:", font=ctk.CTkFont(size=12, weight="bold"), anchor="w").pack(side="left")

        c_btn = ctk.CTkButton(r_top, text="📋 Copy", width=60, height=20, font=ctk.CTkFont(size=11), command=self._copy_data_out)
        c_btn.pack(side="right")

        self.data_out = ctk.CTkTextbox(d_right, font=ctk.CTkFont(family="Courier", size=12))
        self.data_out.pack(fill="both", expand=True)

    def _convert_csv_to_json(self):
        raw = self.data_in.get("1.0", "end-1c").strip()
        if not raw:
            return
        try:
            reader = csv.DictReader(io.StringIO(raw))
            rows = list(reader)
            out = json.dumps(rows, indent=2)
            self.data_out.delete("1.0", "end")
            self.data_out.insert("1.0", out)
            self.show_toast("Converted", f"Converted {len(rows)} records to JSON", level="success")
        except Exception as e:
            self.show_toast("CSV Error", str(e), level="error")

    def _convert_json_to_csv(self):
        raw = self.data_in.get("1.0", "end-1c").strip()
        if not raw:
            return
        try:
            data = json.loads(raw)
            if not isinstance(data, list) or not data:
                raise ValueError("JSON must be a non-empty list of objects")
            
            output = io.StringIO()
            fieldnames = list(data[0].keys())
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
            
            self.data_out.delete("1.0", "end")
            self.data_out.insert("1.0", output.getvalue())
            self.show_toast("Converted", f"Converted {len(data)} items to CSV", level="success")
        except Exception as e:
            self.show_toast("JSON Error", str(e), level="error")

    def _copy_data_out(self):
        val = self.data_out.get("1.0", "end-1c")
        if val:
            self.clipboard_clear()
            self.clipboard_append(val)
            self.show_toast("Copied", "Data copied to clipboard", level="info")
