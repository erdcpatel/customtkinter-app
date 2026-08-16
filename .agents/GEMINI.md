# CustomTkinter Studio — Project Rules

## Architecture

- This is a modular multi-page CustomTkinter desktop application.
- All feature pages live in `pages/` and are auto-discovered by `core/page_loader.py`.
- Pages must inherit from `core.base_page.BasePage` and define a `PAGE_METADATA` dict.
- Shared reusable UI widgets belong in `components/`.
- Framework internals (config, logging, worker, page loader) are in `core/`.
- Utility functions and helpers go in `utils/`.

## Coding Conventions

- Use `from __future__ import annotations` at the top of every module.
- Use `if TYPE_CHECKING: from main import App` to avoid circular imports.
- All page constructors must accept `(parent: ctk.CTkBaseClass, app: App)`.
- Use dual-value color tuples `(light_color, dark_color)` instead of single colors.
- Always cancel `self.after()` timers in `on_unmount()` to prevent `TclError`.
- Always close Matplotlib figures with `plt.close(fig)` in `on_unmount()`.
- Never modify Tkinter widgets from background threads — use `root.after()` or `BackgroundWorker`.

## File Naming

- Pages: `NN_snake_case.py` where `NN` is a two-digit order number.
- Components: `snake_case.py` in `components/`.
- Tests: `test_*.py` in `tests/`.

## Dependencies

- Python 3.9+ with Tkinter support.
- Virtual environment in `.venv/` (or project-specific path).
- All dependencies listed in `requirements.txt`.

## Testing

- Run tests with: `python -m unittest discover tests`
- Focus unit tests on `core/` and `utils/` modules (non-GUI).
- GUI integration testing by launching the app.
