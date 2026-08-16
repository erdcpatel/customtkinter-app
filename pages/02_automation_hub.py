from __future__ import annotations
import os
import time
from pathlib import Path
from tkinter import filedialog
from typing import TYPE_CHECKING
import customtkinter as ctk

from core.base_page import BasePage
from components.log_console import LogConsole
from utils.file_ops import calculate_hash, format_bytes

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "Automation Hub",
    "icon": "⚡",
    "order": 2,
    "category": "Automation",
    "description": "Multi-threaded batch file organizer, hash generator, and task runner."
}


class AutomationHubPage(BasePage):
    """
    Task runner interface for batch filesystem automations with
    real-time progress, live logging, and thread cancellation.
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self.create_header(
            title="Automation Hub",
            subtitle="Configure and execute asynchronous batch processing tasks"
        )
        self._build_ui()

    def _build_ui(self):
        main_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        # --- Top Config Card ---
        cfg_card = self.create_card(main_scroll)
        cfg_card.pack(fill="x", pady=(0, 16))

        cfg_title = ctk.CTkLabel(
            cfg_card,
            text="🛠 Automation Task Configuration",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        cfg_title.pack(fill="x", padx=16, pady=(14, 12))

        # Mode Selection
        row_mode = ctk.CTkFrame(cfg_card, fg_color="transparent")
        row_mode.pack(fill="x", padx=16, pady=(0, 10))

        mode_lbl = ctk.CTkLabel(row_mode, text="Operation Mode:", font=ctk.CTkFont(size=12, weight="bold"), width=130, anchor="w")
        mode_lbl.pack(side="left")

        self.mode_menu = ctk.CTkOptionMenu(
            row_mode,
            values=[
                "Organize Files by Extension",
                "Calculate File Hashes (SHA-256)",
                "Scan for Duplicate Files"
            ],
            width=260
        )
        self.mode_menu.pack(side="left", padx=(0, 16))

        self.dry_run_switch = ctk.CTkSwitch(row_mode, text="Dry-Run (Simulate only)")
        self.dry_run_switch.select()
        self.dry_run_switch.pack(side="left")

        # Source Directory Picker
        row_src = ctk.CTkFrame(cfg_card, fg_color="transparent")
        row_src.pack(fill="x", padx=16, pady=(0, 10))

        src_lbl = ctk.CTkLabel(row_src, text="Source Folder:", font=ctk.CTkFont(size=12, weight="bold"), width=130, anchor="w")
        src_lbl.pack(side="left")

        self.src_entry = ctk.CTkEntry(row_src, placeholder_text="Select source directory...")
        self.src_entry.insert(0, str(Path.home() / "Downloads"))
        self.src_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        src_btn = ctk.CTkButton(row_src, text="Browse...", width=90, command=self._browse_src)
        src_btn.pack(side="left")

        # Target Directory Picker
        row_dst = ctk.CTkFrame(cfg_card, fg_color="transparent")
        row_dst.pack(fill="x", padx=16, pady=(0, 16))

        dst_lbl = ctk.CTkLabel(row_dst, text="Target Folder:", font=ctk.CTkFont(size=12, weight="bold"), width=130, anchor="w")
        dst_lbl.pack(side="left")

        self.dst_entry = ctk.CTkEntry(row_dst, placeholder_text="Select target output directory...")
        self.dst_entry.insert(0, str(Path.home() / "Downloads" / "Organized"))
        self.dst_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        dst_btn = ctk.CTkButton(row_dst, text="Browse...", width=90, command=self._browse_dst)
        dst_btn.pack(side="left")

        # --- Action & Progress Control Card ---
        exec_card = self.create_card(main_scroll)
        exec_card.pack(fill="x", pady=(0, 16))

        exec_inner = ctk.CTkFrame(exec_card, fg_color="transparent")
        exec_inner.pack(fill="x", padx=16, pady=14)

        self.run_btn = ctk.CTkButton(
            exec_inner,
            text="▶ Execute Task",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color=("#1f883d", "#238636"),
            hover_color=("#1a7f37", "#2ea043"),
            width=140,
            command=self._start_task
        )
        self.run_btn.pack(side="left", padx=(0, 8))

        self.stop_btn = ctk.CTkButton(
            exec_inner,
            text="⏹ Stop / Cancel",
            font=ctk.CTkFont(size=13),
            fg_color=("#cf222e", "#da3633"),
            hover_color=("#a40e26", "#b62324"),
            state="disabled",
            width=130,
            command=self._cancel_task
        )
        self.stop_btn.pack(side="left", padx=(0, 16))

        # Progress Bar & Info
        pbar_box = ctk.CTkFrame(exec_inner, fg_color="transparent")
        pbar_box.pack(side="left", fill="x", expand=True)

        self.pbar = ctk.CTkProgressBar(pbar_box, height=10)
        self.pbar.set(0)
        self.pbar.pack(fill="x", pady=(2, 4))

        self.progress_lbl = ctk.CTkLabel(
            pbar_box,
            text="Ready to run task.",
            font=ctk.CTkFont(size=11),
            text_color=("gray40", "gray65"),
            anchor="w"
        )
        self.progress_lbl.pack(fill="x")

        # --- Bottom Console Output ---
        self.console = LogConsole(main_scroll, height=280, title="Automation Output Console")
        self.console.pack(fill="both", expand=True)

    def _browse_src(self):
        d = filedialog.askdirectory(initialdir=self.src_entry.get() or str(Path.home()))
        if d:
            self.src_entry.delete(0, "end")
            self.src_entry.insert(0, d)

    def _browse_dst(self):
        d = filedialog.askdirectory(initialdir=self.dst_entry.get() or str(Path.home()))
        if d:
            self.dst_entry.delete(0, "end")
            self.dst_entry.insert(0, d)

    def _start_task(self):
        src_path = Path(self.src_entry.get().strip())
        dst_path = Path(self.dst_entry.get().strip())
        mode = self.mode_menu.get()
        is_dry_run = bool(self.dry_run_switch.get())

        if not src_path.exists():
            self.show_toast("Invalid Path", "Source folder does not exist!", level="error")
            return

        self.run_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.pbar.set(0)
        self.console.clear()
        self.console.append_log(f"Starting automation: '{mode}'...", level="INFO")
        self.console.append_log(f"Source: {src_path}", level="INFO")
        self.console.append_log(f"Dry Run: {is_dry_run}", level="INFO")

        def _task_worker(context):
            files = [f for f in src_path.glob("*") if f.is_file() and not f.name.startswith(".")]
            total = len(files)

            if total == 0:
                context.log("No valid files found in source folder.")
                return 0

            context.log(f"Found {total} files to process.")

            if "Organize" in mode:
                import shutil
                for idx, file in enumerate(files, 1):
                    context.check_cancelled()
                    ext = file.suffix.lstrip(".").lower() or "other"
                    target_dir = dst_path / ext
                    target_file = target_dir / file.name

                    if is_dry_run:
                        context.log(f"[DRY-RUN] {file.name} -> {target_dir.name}/{file.name}")
                    else:
                        target_dir.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(file, target_file)
                        context.log(f"[COPIED] {file.name} -> {target_dir.name}/{file.name}")

                    progress = idx / total
                    context.set_progress(progress, f"Processed {idx}/{total} files ({int(progress*100)}%)")
                    time.sleep(0.03)

            elif "Hashes" in mode:
                for idx, file in enumerate(files, 1):
                    context.check_cancelled()
                    h = calculate_hash(file, algorithm="sha256")
                    sz = format_bytes(file.stat().st_size)
                    context.log(f"[SHA256] {file.name} ({sz}): {h}")

                    progress = idx / total
                    context.set_progress(progress, f"Hashed {idx}/{total} files ({int(progress*100)}%)")
                    time.sleep(0.02)

            elif "Duplicate" in mode:
                hashes = {}
                duplicates = 0
                for idx, file in enumerate(files, 1):
                    context.check_cancelled()
                    h = calculate_hash(file, algorithm="md5")
                    if h in hashes:
                        duplicates += 1
                        context.log(f"⚠️ [DUPLICATE] '{file.name}' matches '{hashes[h].name}'")
                    else:
                        hashes[h] = file
                        context.log(f"[UNIQUE] {file.name}")

                    progress = idx / total
                    context.set_progress(progress, f"Scanned {idx}/{total} files ({int(progress*100)}%)")
                    time.sleep(0.02)
                context.log(f"Scan complete. Found {duplicates} duplicate files.")

            return total

        def _on_progress(val, text):
            self.pbar.set(val)
            self.progress_lbl.configure(text=text)

        def _on_log(msg):
            level = "WARNING" if "DUPLICATE" in msg or "DRY-RUN" in msg else "INFO"
            self.console.append_log(msg, level=level)

        def _on_success(count):
            self.progress_lbl.configure(text=f"Completed {count} files.")
            self.console.append_log(f"Task finished successfully. Total files: {count}", level="SUCCESS")
            self.show_toast("Task Complete", f"Processed {count} files successfully.", level="success")

        def _on_error(err, tb):
            if isinstance(err, InterruptedError):
                self.progress_lbl.configure(text="Cancelled by user.")
                self.console.append_log("Task was cancelled by user.", level="WARNING")
                self.show_toast("Cancelled", "Task cancelled.", level="warning")
            else:
                self.progress_lbl.configure(text="Execution error.")
                self.console.append_log(f"Error: {err}", level="ERROR")
                self.show_toast("Error", str(err), level="error")

        def _on_complete():
            self.run_btn.configure(state="normal")
            self.stop_btn.configure(state="disabled")

        self.run_async(
            target=_task_worker,
            on_progress=_on_progress,
            on_log=_on_log,
            on_success=_on_success,
            on_error=_on_error,
            on_complete=_on_complete
        )

    def _cancel_task(self):
        if self.worker.is_running:
            self.worker.cancel()
            self.stop_btn.configure(state="disabled")
            self.progress_lbl.configure(text="Cancelling...")
