import json
import os
from pathlib import Path
from typing import Any, Dict, Optional, Callable


class AppConfig:
    """
    Manages persistent application settings and runtime configuration.
    Settings are saved to and loaded from a JSON file.
    """

    DEFAULT_SETTINGS: Dict[str, Any] = {
        "appearance_mode": "System",  # "System", "Dark", "Light"
        "color_theme": "blue",        # "blue", "dark-blue", "green"
        "window_width": 1180,
        "window_height": 760,
        "window_min_width": 900,
        "window_min_height": 600,
        "active_page": "01_dashboard",
        "log_level": "INFO",
        "auto_refresh_dashboard": True,
        "dashboard_refresh_interval_sec": 3,
        "default_export_dir": str(Path.home() / "Downloads"),
        "recent_api_endpoints": [
            "https://jsonplaceholder.typicode.com/posts/1",
            "https://httpbin.org/get",
            "https://api.github.com/zen"
        ]
    }

    def __init__(self, config_dir: Optional[Path] = None):
        if config_dir is None:
            self.config_dir = Path.home() / ".customtkinter_app"
        else:
            self.config_dir = config_dir

        self.config_file = self.config_dir / "config.json"
        self._settings: Dict[str, Any] = dict(self.DEFAULT_SETTINGS)
        self._listeners: list[Callable[[str, Any], None]] = []
        self.load()

    def load(self) -> None:
        """Load settings from JSON file if present."""
        if self.config_file.exists():
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    self._settings.update(loaded)
            except Exception as e:
                print(f"[AppConfig] Failed to load config: {e}. Using defaults.")
        else:
            self.save()

    def save(self) -> None:
        """Save current settings to JSON file."""
        try:
            self.config_dir.mkdir(parents=True, exist_ok=True)
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self._settings, f, indent=2)
        except Exception as e:
            print(f"[AppConfig] Failed to save config: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve a setting value."""
        return self._settings.get(key, default)

    def set(self, key: str, value: Any, auto_save: bool = True) -> None:
        """Update a setting and notify listeners."""
        old_val = self._settings.get(key)
        if old_val != value:
            self._settings[key] = value
            if auto_save:
                self.save()
            self._notify(key, value)

    def add_listener(self, callback: Callable[[str, Any], None]) -> None:
        """Add a callback when any setting changes."""
        self._listeners.append(callback)

    def remove_listener(self, callback: Callable[[str, Any], None]) -> None:
        """Remove a previously registered listener."""
        if callback in self._listeners:
            self._listeners.remove(callback)

    def _notify(self, key: str, value: Any) -> None:
        for listener in self._listeners:
            try:
                listener(key, value)
            except Exception as e:
                print(f"[AppConfig] Error in listener: {e}")

    @property
    def appearance_mode(self) -> str:
        return self.get("appearance_mode", "System")

    @appearance_mode.setter
    def appearance_mode(self, mode: str) -> None:
        self.set("appearance_mode", mode)

    @property
    def color_theme(self) -> str:
        return self.get("color_theme", "blue")

    @color_theme.setter
    def color_theme(self, theme: str) -> None:
        self.set("color_theme", theme)
