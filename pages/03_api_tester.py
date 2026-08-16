from __future__ import annotations
import json
import time
from typing import TYPE_CHECKING, Optional
import customtkinter as ctk

from core.base_page import BasePage
from utils.formatters import safe_json_format

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "API Tester",
    "icon": "🌐",
    "order": 3,
    "category": "Tools",
    "description": "Desktop HTTP / REST API client and Webhook tester."
}


class ApiTesterPage(BasePage):
    """
    HTTP REST Client and Webhook tester with syntax formatting,
    response status badges, and non-blocking asynchronous requests.
    """

    PRESETS = [
        ("JSONPlaceholder Post #1", "GET", "https://jsonplaceholder.typicode.com/posts/1", ""),
        ("JSONPlaceholder List", "GET", "https://jsonplaceholder.typicode.com/posts?_limit=5", ""),
        ("HTTPBin GET Headers", "GET", "https://httpbin.org/get", ""),
        ("HTTPBin POST JSON", "POST", "https://httpbin.org/post", '{\n  "message": "Hello from CustomTkinter",\n  "status": "active"\n}'),
        ("GitHub Zen", "GET", "https://api.github.com/zen", "")
    ]

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self.create_header(
            title="REST API & Webhook Client",
            subtitle="Send asynchronous HTTP requests and inspect responses in real-time"
        )
        self._build_ui()

    def _build_ui(self):
        # Split container into 2 columns: Request builder (left) and Response viewer (right)
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        container.columnconfigure(0, weight=1)
        container.columnconfigure(1, weight=1)
        container.rowconfigure(0, weight=1)

        # ==================== LEFT: REQUEST BUILDER ====================
        req_card = self.create_card(container)
        req_card.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        req_header = ctk.CTkFrame(req_card, fg_color="transparent")
        req_header.pack(fill="x", padx=14, pady=(12, 6))

        req_title = ctk.CTkLabel(
            req_header,
            text="📡 Request Configuration",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        req_title.pack(side="left")

        # Preset Dropdown
        self.preset_menu = ctk.CTkOptionMenu(
            req_header,
            values=[p[0] for p in self.PRESETS],
            command=self._apply_preset,
            width=170,
            height=24,
            font=ctk.CTkFont(size=11)
        )
        self.preset_menu.set("Presets...")
        self.preset_menu.pack(side="right")

        # URL + Method Row
        url_row = ctk.CTkFrame(req_card, fg_color="transparent")
        url_row.pack(fill="x", padx=14, pady=(6, 10))

        self.method_menu = ctk.CTkOptionMenu(
            url_row,
            values=["GET", "POST", "PUT", "DELETE", "PATCH"],
            width=90,
            height=32,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.method_menu.set("GET")
        self.method_menu.pack(side="left", padx=(0, 8))

        self.url_entry = ctk.CTkEntry(
            url_row,
            placeholder_text="https://api.example.com/endpoint",
            height=32
        )
        self.url_entry.insert(0, "https://jsonplaceholder.typicode.com/posts/1")
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.send_btn = ctk.CTkButton(
            url_row,
            text="🚀 Send",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=80,
            height=32,
            fg_color=("#1f883d", "#238636"),
            hover_color=("#1a7f37", "#2ea043"),
            command=self._send_request
        )
        self.send_btn.pack(side="left")

        # Request Tabs (Body / Headers)
        req_tabs = ctk.CTkTabview(req_card, height=340)
        req_tabs.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        body_tab = req_tabs.add("Body (JSON)")
        headers_tab = req_tabs.add("Headers")

        # Body tab
        body_ctrls = ctk.CTkFrame(body_tab, fg_color="transparent")
        body_ctrls.pack(fill="x", pady=(2, 6))

        fmt_btn = ctk.CTkButton(
            body_ctrls,
            text="Format JSON",
            width=90,
            height=24,
            font=ctk.CTkFont(size=11),
            command=self._format_request_body
        )
        fmt_btn.pack(side="left")

        clear_b_btn = ctk.CTkButton(
            body_ctrls,
            text="Clear",
            width=60,
            height=24,
            font=ctk.CTkFont(size=11),
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray38"),
            command=lambda: self.body_box.delete("1.0", "end")
        )
        clear_b_btn.pack(side="left", padx=6)

        self.body_box = ctk.CTkTextbox(
            body_tab,
            font=ctk.CTkFont(family="Courier", size=11),
            wrap="none"
        )
        self.body_box.pack(fill="both", expand=True)

        # Headers tab
        self.headers_box = ctk.CTkTextbox(
            headers_tab,
            font=ctk.CTkFont(family="Courier", size=11),
            wrap="none"
        )
        self.headers_box.pack(fill="both", expand=True, pady=4)
        self.headers_box.insert("1.0", "Content-Type: application/json\nUser-Agent: CustomTkinter-Studio/1.0")

        # ==================== RIGHT: RESPONSE VIEWER ====================
        res_card = self.create_card(container)
        res_card.grid(row=0, column=1, padx=(8, 0), sticky="nsew")

        res_header = ctk.CTkFrame(res_card, fg_color="transparent")
        res_header.pack(fill="x", padx=14, pady=(12, 6))

        res_title = ctk.CTkLabel(
            res_header,
            text="📥 Response",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        res_title.pack(side="left")

        # Status Badge & Time
        self.status_badge = ctk.CTkLabel(
            res_header,
            text="Status: --",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=("gray85", "gray25"),
            corner_radius=6,
            padx=8,
            pady=3
        )
        self.status_badge.pack(side="right", padx=(6, 0))

        self.time_lbl = ctk.CTkLabel(
            res_header,
            text="Time: -- ms",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray60")
        )
        self.time_lbl.pack(side="right", padx=6)

        # Response Tabs (Formatted / Headers)
        self.res_tabs = ctk.CTkTabview(res_card, height=380)
        self.res_tabs.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        res_body_tab = self.res_tabs.add("Response Body")
        res_hdr_tab = self.res_tabs.add("Headers")

        # Body controls
        res_ctrls = ctk.CTkFrame(res_body_tab, fg_color="transparent")
        res_ctrls.pack(fill="x", pady=(2, 6))

        copy_res_btn = ctk.CTkButton(
            res_ctrls,
            text="📋 Copy Response",
            width=110,
            height=24,
            font=ctk.CTkFont(size=11),
            command=self._copy_response
        )
        copy_res_btn.pack(side="left")

        self.res_box = ctk.CTkTextbox(
            res_body_tab,
            font=ctk.CTkFont(family="Courier", size=11),
            wrap="none"
        )
        self.res_box.pack(fill="both", expand=True)

        self.res_headers_box = ctk.CTkTextbox(
            res_hdr_tab,
            font=ctk.CTkFont(family="Courier", size=11),
            wrap="none"
        )
        self.res_headers_box.pack(fill="both", expand=True)

    def _apply_preset(self, preset_name: str):
        for name, method, url, body in self.PRESETS:
            if name == preset_name:
                self.method_menu.set(method)
                self.url_entry.delete(0, "end")
                self.url_entry.insert(0, url)
                self.body_box.delete("1.0", "end")
                if body:
                    self.body_box.insert("1.0", body)
                break

    def _format_request_body(self):
        raw = self.body_box.get("1.0", "end-1c").strip()
        if raw:
            try:
                formatted = safe_json_format(raw)
                self.body_box.delete("1.0", "end")
                self.body_box.insert("1.0", formatted)
            except Exception as e:
                self.show_toast("JSON Error", str(e), level="error")

    def _send_request(self):
        url = self.url_entry.get().strip()
        method = self.method_menu.get().upper()
        raw_body = self.body_box.get("1.0", "end-1c").strip()
        raw_headers = self.headers_box.get("1.0", "end-1c").strip()

        if not url:
            self.show_toast("Invalid URL", "Please enter a valid request URL", level="warning")
            return

        # Parse headers
        headers = {}
        for line in raw_headers.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip()] = v.strip()

        self.send_btn.configure(state="disabled", text="Sending...")
        self.status_badge.configure(text="Connecting...", fg_color=("gray85", "gray25"), text_color=("black", "white"))

        def _do_http():
            import requests
            start_t = time.time()
            data = raw_body if raw_body else None
            
            resp = requests.request(
                method=method,
                url=url,
                headers=headers,
                data=data.encode("utf-8") if data else None,
                timeout=15
            )
            elapsed_ms = int((time.time() - start_t) * 1000)
            return resp, elapsed_ms

        def _on_success(result):
            resp, elapsed_ms = result
            status_code = resp.status_code
            self.time_lbl.configure(text=f"Time: {elapsed_ms} ms")

            # Status color badge
            if 200 <= status_code < 300:
                badge_fg = ("#dafbe1", "#1a4627")
                badge_txt = ("#1a7f37", "#3fb950")
            elif 300 <= status_code < 400:
                badge_fg = ("#fff8c5", "#4d3800")
                badge_txt = ("#9e6a03", "#d29922")
            else:
                badge_fg = ("#ffebe9", "#4c1c1f")
                badge_txt = ("#cf222e", "#f85149")

            self.status_badge.configure(
                text=f"{status_code} {resp.reason}",
                fg_color=badge_fg,
                text_color=badge_txt
            )

            # Response body formatting
            try:
                formatted_body = json.dumps(resp.json(), indent=2)
            except Exception:
                formatted_body = resp.text

            self.res_box.delete("1.0", "end")
            self.res_box.insert("1.0", formatted_body)

            # Response headers
            hdr_text = "\n".join(f"{k}: {v}" for k, v in resp.headers.items())
            self.res_headers_box.delete("1.0", "end")
            self.res_headers_box.insert("1.0", hdr_text)

            self.show_toast("Success", f"{method} {status_code} received ({elapsed_ms}ms)", level="success")

        def _on_error(err, tb):
            self.status_badge.configure(
                text="Error",
                fg_color=("#ffebe9", "#4c1c1f"),
                text_color=("#cf222e", "#f85149")
            )
            self.res_box.delete("1.0", "end")
            self.res_box.insert("1.0", f"Request Failed:\n{err}\n\n{tb}")
            self.show_toast("Request Error", str(err), level="error")

        def _on_complete():
            self.send_btn.configure(state="normal", text="🚀 Send")

        self.run_async(
            target=_do_http,
            on_success=_on_success,
            on_error=_on_error,
            on_complete=_on_complete
        )

    def _copy_response(self):
        text = self.res_box.get("1.0", "end-1c")
        if text:
            try:
                self.clipboard_clear()
                self.clipboard_append(text)
                self.show_toast("Copied", "Response copied to clipboard", level="info")
            except Exception as e:
                self.show_toast("Error", str(e), level="error")
