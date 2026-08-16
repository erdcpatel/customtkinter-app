from __future__ import annotations
import webbrowser
from typing import TYPE_CHECKING, List, Dict, Any, Optional
import customtkinter as ctk

from core.base_page import BasePage

if TYPE_CHECKING:
    from main import App

PAGE_METADATA = {
    "title": "GitHub PR Manager",
    "icon": "🐙",
    "order": 7,
    "category": "Automation",
    "description": "Manage and inspect pull requests across multiple repositories using GitHub PAT."
}


class GitHubPrManagerPage(BasePage):
    """
    GitHub Pull Request Manager.
    Stores GitHub Personal Access Token (PAT) and repository lists in AppConfig.
    Fetches PRs asynchronously with non-blocking UI.
    """

    def __init__(self, parent: ctk.CTkBaseClass, app: App):
        super().__init__(parent, app)
        self._prs_data: List[Dict[str, Any]] = []

        self.create_header(
            title="GitHub PR Manager",
            subtitle="Review, filter, and track pull requests across your GitHub repositories"
        )
        self._build_ui()

    def _build_ui(self):
        # Top-level scrollable layout
        main_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main_scroll.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        # --- 1. CONFIGURATION & AUTH CARD ---
        cfg_card = self.create_card(main_scroll)
        cfg_card.pack(fill="x", pady=(0, 14))

        cfg_header = ctk.CTkFrame(cfg_card, fg_color="transparent")
        cfg_header.pack(fill="x", padx=16, pady=(12, 8))

        ctk.CTkLabel(
            cfg_header,
            text="🔑 GitHub Authentication & Target Repositories",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        ).pack(side="left")

        save_btn = ctk.CTkButton(
            cfg_header,
            text="💾 Save Config",
            width=110,
            height=26,
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._save_credentials
        )
        save_btn.pack(side="right")

        # PAT Token Row
        row_pat = ctk.CTkFrame(cfg_card, fg_color="transparent")
        row_pat.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(
            row_pat,
            text="GitHub PAT Token:",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=140,
            anchor="w"
        ).pack(side="left")

        self.token_entry = ctk.CTkEntry(
            row_pat,
            placeholder_text="github_pat_... or ghp_... (Stored in app config)",
            show="•"
        )
        saved_token = self.config.get("github_token", "")
        if saved_token:
            self.token_entry.insert(0, saved_token)
        self.token_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.show_token_var = ctk.BooleanVar(value=False)
        show_token_cb = ctk.CTkCheckBox(
            row_pat,
            text="Show",
            variable=self.show_token_var,
            command=self._toggle_token_visibility,
            width=60,
            font=ctk.CTkFont(size=11)
        )
        show_token_cb.pack(side="left")

        # Repositories Row
        row_repos = ctk.CTkFrame(cfg_card, fg_color="transparent")
        row_repos.pack(fill="x", padx=16, pady=(0, 14))

        ctk.CTkLabel(
            row_repos,
            text="Watched Repositories:",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=140,
            anchor="w"
        ).pack(side="left")

        self.repos_entry = ctk.CTkEntry(
            row_repos,
            placeholder_text="Comma-separated: owner/repo1, owner/repo2"
        )
        saved_repos = self.config.get("github_repos", "tomschimansky/CustomTkinter, psf/requests")
        self.repos_entry.insert(0, saved_repos)
        self.repos_entry.pack(side="left", fill="x", expand=True)

        # --- 2. CONTROLS & FILTER BAR ---
        ctrl_card = self.create_card(main_scroll)
        ctrl_card.pack(fill="x", pady=(0, 14))

        ctrl_inner = ctk.CTkFrame(ctrl_card, fg_color="transparent")
        ctrl_inner.pack(fill="x", padx=16, pady=12)

        self.fetch_btn = ctk.CTkButton(
            ctrl_inner,
            text="🔄 Fetch Pull Requests",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=170,
            height=32,
            fg_color=("#1f883d", "#238636"),
            hover_color=("#1a7f37", "#2ea043"),
            command=self._fetch_prs
        )
        self.fetch_btn.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(ctrl_inner, text="State:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(0, 4))
        self.state_menu = ctk.CTkOptionMenu(
            ctrl_inner,
            values=["open", "closed", "all"],
            width=90,
            height=28,
            command=lambda _: self._apply_filter()
        )
        self.state_menu.set("open")
        self.state_menu.pack(side="left", padx=(0, 12))

        # Search filter
        self.search_entry = ctk.CTkEntry(
            ctrl_inner,
            placeholder_text="🔍 Filter by title, author, or repo...",
            height=28
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.search_entry.bind("<KeyRelease>", lambda e: self._apply_filter())

        self.status_count_lbl = ctk.CTkLabel(
            ctrl_inner,
            text="0 PRs",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("gray40", "gray65"),
            width=70
        )
        self.status_count_lbl.pack(side="right")

        # --- 3. PR LIST CONTAINER ---
        self.pr_list_container = ctk.CTkFrame(main_scroll, fg_color="transparent")
        self.pr_list_container.pack(fill="both", expand=True)

        # Initial Empty State / Welcome
        self._render_empty_state("Click '🔄 Fetch Pull Requests' to load data from your repositories.")

    def _toggle_token_visibility(self):
        if self.show_token_var.get():
            self.token_entry.configure(show="")
        else:
            self.token_entry.configure(show="•")

    def _save_credentials(self):
        token = self.token_entry.get().strip()
        repos = self.repos_entry.get().strip()

        self.config.set("github_token", token)
        self.config.set("github_repos", repos)
        self.show_toast("Saved", "GitHub configuration saved to application settings!", level="success")

    def _render_empty_state(self, message: str):
        for w in self.pr_list_container.winfo_children():
            w.destroy()

        card = self.create_card(self.pr_list_container)
        card.pack(fill="x", pady=10)

        lbl = ctk.CTkLabel(
            card,
            text=message,
            font=ctk.CTkFont(size=13),
            text_color=("gray40", "gray60"),
            pady=30
        )
        lbl.pack()

    def _fetch_prs(self):
        token = self.token_entry.get().strip()
        raw_repos = self.repos_entry.get().strip()
        state_filter = self.state_menu.get()

        repos = [r.strip() for r in raw_repos.split(",") if r.strip()]
        if not repos:
            self.show_toast("No Repos", "Please specify at least one repository (e.g. owner/repo)", level="warning")
            return

        self.fetch_btn.configure(state="disabled", text="Fetching...")
        self.status_count_lbl.configure(text="Loading...")

        def _worker(context):
            from github import Github, Auth
            results = []

            # Initialize client with token or unauthenticated
            if token:
                auth = Auth.Token(token)
                gh = Github(auth=auth, timeout=15)
            else:
                context.log("No PAT token provided. Using unauthenticated public rate limit.")
                gh = Github(timeout=15)

            for repo_name in repos:
                context.check_cancelled()
                try:
                    context.log(f"Querying repository: {repo_name}...")
                    repo = gh.get_repo(repo_name)
                    pulls = repo.get_pulls(state=state_filter, sort="updated", direction="desc")

                    # Limit to top 15 PRs per repo to keep UI fast
                    for pr in pulls[:15]:
                        results.append({
                            "id": pr.id,
                            "number": pr.number,
                            "title": pr.title,
                            "repo": repo_name,
                            "author": pr.user.login if pr.user else "ghost",
                            "avatar_url": pr.user.avatar_url if pr.user else "",
                            "state": pr.state,
                            "is_draft": getattr(pr, "draft", False),
                            "html_url": pr.html_url,
                            "comments": pr.comments,
                            "created_at": pr.created_at.strftime("%Y-%m-%d"),
                            "updated_at": pr.updated_at.strftime("%Y-%m-%d %H:%M")
                        })
                except Exception as e:
                    context.log(f"Error querying {repo_name}: {e}")

            return results

        def _on_success(prs: List[Dict[str, Any]]):
            self._prs_data = prs
            self._apply_filter()
            self.show_toast("PRs Loaded", f"Fetched {len(prs)} pull requests successfully.", level="success")

        def _on_error(err, tb):
            self.show_toast("GitHub Error", str(err), level="error")
            self._render_empty_state(f"Failed to fetch PRs: {err}\nCheck your token permissions or repository names.")

        def _on_complete():
            self.fetch_btn.configure(state="normal", text="🔄 Fetch Pull Requests")

        self.run_async(
            target=_worker,
            on_success=_on_success,
            on_error=_on_error,
            on_complete=_on_complete
        )

    def _apply_filter(self):
        query = self.search_entry.get().strip().lower()
        selected_state = self.state_menu.get().lower()

        filtered = []
        for pr in self._prs_data:
            if selected_state != "all" and pr["state"] != selected_state:
                continue
            if query:
                text_blob = f"{pr['title']} {pr['author']} {pr['repo']} #{pr['number']}".lower()
                if query not in text_blob:
                    continue
            filtered.append(pr)

        self.status_count_lbl.configure(text=f"{len(filtered)} PRs")
        self._render_pr_cards(filtered)

    def _render_pr_cards(self, pr_list: List[Dict[str, Any]]):
        for w in self.pr_list_container.winfo_children():
            w.destroy()

        if not pr_list:
            self._render_empty_state("No pull requests match the current filters.")
            return

        for pr in pr_list:
            card = self.create_card(self.pr_list_container)
            card.pack(fill="x", pady=4)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="x", padx=14, pady=10)

            # Left side: Repo badge, PR #, Title, Author & Date
            left_col = ctk.CTkFrame(inner, fg_color="transparent")
            left_col.pack(side="left", fill="x", expand=True)

            top_line = ctk.CTkFrame(left_col, fg_color="transparent")
            top_line.pack(fill="x", anchor="w")

            # Repo pill badge
            repo_badge = ctk.CTkLabel(
                top_line,
                text=f"📦 {pr['repo']}",
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=("gray85", "gray25"),
                corner_radius=6,
                padx=6,
                pady=2
            )
            repo_badge.pack(side="left", padx=(0, 8))

            # State Pill Badge
            if pr["is_draft"]:
                st_color = ("#e1e4e8", "#30363d")
                st_text_color = ("gray40", "gray70")
                st_label = "Draft"
            elif pr["state"] == "open":
                st_color = ("#dafbe1", "#1a4627")
                st_text_color = ("#1a7f37", "#3fb950")
                st_label = "Open"
            else:
                st_color = ("#f1e5ff", "#38235d")
                st_text_color = ("#6f42c1", "#a371f7")
                st_label = "Closed"

            state_badge = ctk.CTkLabel(
                top_line,
                text=f"● {st_label}",
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=st_color,
                text_color=st_text_color,
                corner_radius=6,
                padx=6,
                pady=2
            )
            state_badge.pack(side="left", padx=(0, 8))

            num_lbl = ctk.CTkLabel(
                top_line,
                text=f"#{pr['number']}",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=("gray40", "gray60")
            )
            num_lbl.pack(side="left")

            # Title
            title_lbl = ctk.CTkLabel(
                left_col,
                text=pr["title"],
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
                justify="left"
            )
            title_lbl.pack(fill="x", anchor="w", pady=(2, 2))

            # Sub meta
            meta_lbl = ctk.CTkLabel(
                left_col,
                text=f"Opened by @{pr['author']} on {pr['created_at']}  •  Updated {pr['updated_at']}  •  💬 {pr['comments']} comments",
                font=ctk.CTkFont(size=11),
                text_color=("gray50", "gray60"),
                anchor="w"
            )
            meta_lbl.pack(fill="x", anchor="w")

            # Right Action Buttons
            right_col = ctk.CTkFrame(inner, fg_color="transparent")
            right_col.pack(side="right", padx=(10, 0))

            open_btn = ctk.CTkButton(
                right_col,
                text="🔗 Open PR",
                width=90,
                height=28,
                font=ctk.CTkFont(size=11),
                command=lambda url=pr["html_url"]: webbrowser.open(url)
            )
            open_btn.pack(side="left", padx=4)

            copy_btn = ctk.CTkButton(
                right_col,
                text="📋 Copy URL",
                width=80,
                height=28,
                font=ctk.CTkFont(size=11),
                fg_color=("gray75", "gray28"),
                hover_color=("gray65", "gray38"),
                command=lambda url=pr["html_url"]: self._copy_url(url)
            )
            copy_btn.pack(side="left", padx=4)

    def _copy_url(self, url: str):
        try:
            self.clipboard_clear()
            self.clipboard_append(url)
            self.show_toast("Copied", "PR URL copied to clipboard", level="info")
        except Exception as e:
            self.show_toast("Error", str(e), level="error")
