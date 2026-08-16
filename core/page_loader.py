import os
import sys
import importlib
import importlib.util
import inspect
import traceback
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, Optional, Type, List, TYPE_CHECKING
import customtkinter as ctk

from core.base_page import BasePage
from components.error_boundary import ErrorBoundaryPage

if TYPE_CHECKING:
    from main import App


@dataclass
class PageDefinition:
    id: str
    file_path: Path
    title: str
    icon: str
    order: int
    category: str
    description: str
    page_class: Optional[Type[BasePage]]
    error: Optional[str] = None
    traceback: Optional[str] = None


class PageRegistry:
    """
    Discovers, imports, and instantiates page modules from the `pages/` directory.
    Provides complete error isolation so broken pages do not crash the app.
    """

    def __init__(self, pages_dir: Path, app: "App"):
        self.pages_dir = pages_dir
        self.app = app
        self.definitions: Dict[str, PageDefinition] = {}
        self.instances: Dict[str, BasePage] = {}

    def discover_pages(self) -> List[PageDefinition]:
        """Scan pages directory and discover all page definitions."""
        self.definitions.clear()

        if not self.pages_dir.exists():
            return []

        python_files = sorted(
            [f for f in self.pages_dir.glob("*.py")
             if not f.name.startswith(("_", ".")) and f.name != "__init__.py"]
        )

        for file_path in python_files:
            page_id = file_path.stem
            defn = self._load_page_definition(page_id, file_path)
            self.definitions[page_id] = defn

        # Sort definitions by order then title
        sorted_defs = sorted(
            self.definitions.values(),
            key=lambda d: (d.order, d.title)
        )
        return sorted_defs

    def _load_page_definition(self, page_id: str, file_path: Path) -> PageDefinition:
        """Dynamically load module and extract metadata and page class."""
        module_name = f"page_mod_{page_id}"

        # Default fallback metadata
        clean_title = page_id
        if "_" in page_id and page_id.split("_")[0].isdigit():
            clean_title = " ".join(page_id.split("_")[1:]).title()
        else:
            clean_title = page_id.replace("_", " ").title()

        title = clean_title
        icon = "📄"
        order = 999
        category = "General"
        description = ""
        page_class = None
        error_msg = None
        tb_str = None

        try:
            # Safely load or reload from file spec
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            if spec is None or spec.loader is None:
                raise ImportError(f"Cannot load spec from {file_path}")
            
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)

            # Extract PAGE_METADATA if present
            meta = getattr(module, "PAGE_METADATA", {})
            if isinstance(meta, dict):
                title = meta.get("title", title)
                icon = meta.get("icon", icon)
                order = meta.get("order", order)
                category = meta.get("category", category)
                description = meta.get("description", description)

            # Find Page class defined within this module (prioritizing BasePage subclasses)
            for _, obj in inspect.getmembers(module, inspect.isclass):
                if obj.__module__ == module.__name__ and issubclass(obj, (BasePage, ctk.CTkFrame)) and obj not in (BasePage, ctk.CTkFrame, ErrorBoundaryPage):
                    if issubclass(obj, BasePage):
                        page_class = obj
                        break
                    elif page_class is None:
                        page_class = obj

            if page_class is None:
                raise ValueError(f"No valid BasePage or CTkFrame subclass found in {file_path.name}")

        except Exception as e:
            error_msg = str(e)
            tb_str = traceback.format_exc()
            self.app.logger.error(f"Failed to load page '{page_id}': {e}\n{tb_str}")

        return PageDefinition(
            id=page_id,
            file_path=file_path,
            title=title,
            icon=icon,
            order=order,
            category=category,
            description=description,
            page_class=page_class,
            error=error_msg,
            traceback=tb_str
        )

    def get_or_create_page(self, page_id: str, container: ctk.CTkFrame) -> BasePage:
        """Get cached instance or safely instantiate page widget."""
        if page_id in self.instances:
            return self.instances[page_id]

        defn = self.definitions.get(page_id)
        if not defn:
            # Re-scan in case it's newly created
            self.discover_pages()
            defn = self.definitions.get(page_id)

        if not defn:
            err_page = ErrorBoundaryPage(
                container, self.app, page_id, page_id,
                f"Page '{page_id}' not found.", ""
            )
            return err_page

        # If page had an error during import, render ErrorBoundaryPage
        if defn.error or defn.page_class is None:
            err_page = ErrorBoundaryPage(
                container, self.app, page_id, defn.title,
                defn.error or "Unknown error", defn.traceback or ""
            )
            return err_page

        try:
            # Instantiate the page class
            instance = defn.page_class(container, self.app)
            self.instances[page_id] = instance
            return instance
        except Exception as e:
            tb_str = traceback.format_exc()
            self.app.logger.error(f"Error instantiating page '{page_id}': {e}\n{tb_str}")
            err_page = ErrorBoundaryPage(
                container, self.app, page_id, defn.title,
                str(e), tb_str
            )
            return err_page

    def reload_page(self, page_id: str, container: ctk.CTkFrame) -> BasePage:
        """Force reload a single page file and re-instantiate its UI."""
        # Unmount old instance if present
        if page_id in self.instances:
            old_inst = self.instances.pop(page_id)
            try:
                if hasattr(old_inst, "on_unmount"):
                    old_inst.on_unmount()
                old_inst.destroy()
            except Exception:
                pass

        file_path = self.pages_dir / f"{page_id}.py"
        defn = self._load_page_definition(page_id, file_path)
        self.definitions[page_id] = defn

        return self.get_or_create_page(page_id, container)
