import unittest
import tempfile
import time
from pathlib import Path
import tkinter as tk

from core.config import AppConfig
from core.worker import BackgroundWorker
from core.page_loader import PageRegistry
from components.error_boundary import ErrorBoundaryPage
from utils.sys_info import get_system_overview, get_live_metrics
from utils.file_ops import format_bytes, calculate_hash
from utils.formatters import to_snake_case, to_camel_case, to_kebab_case, safe_json_format


class DummyApp:
    def __init__(self, config_dir: Path):
        self.config = AppConfig(config_dir=config_dir)
        import logging
        self.logger = logging.getLogger("test_app")
        self.logger.setLevel(logging.DEBUG)


class TestCustomTkinterApp(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_config_persistence(self):
        config = AppConfig(config_dir=self.temp_path)
        self.assertEqual(config.appearance_mode, "System")
        
        # Test setter
        config.appearance_mode = "Dark"
        self.assertEqual(config.appearance_mode, "Dark")
        
        # Reload fresh instance
        config2 = AppConfig(config_dir=self.temp_path)
        self.assertEqual(config2.appearance_mode, "Dark")

    def test_utils_formatters(self):
        self.assertEqual(format_bytes(1024), "1.00 KB")
        self.assertEqual(format_bytes(1048576), "1.00 MB")
        self.assertEqual(to_snake_case("CustomTkinterApp"), "custom_tkinter_app")
        self.assertEqual(to_camel_case("custom_tkinter_app"), "customTkinterApp")
        self.assertEqual(to_kebab_case("CustomTkinterApp"), "custom-tkinter-app")

        raw_json = '{"a":1,"b":2}'
        fmt = safe_json_format(raw_json)
        self.assertIn('"a": 1', fmt)

    def test_system_info(self):
        overview = get_system_overview()
        self.assertIn("os", overview)
        self.assertIn("python_version", overview)
        self.assertIn("cpu_count_logical", overview)

        live = get_live_metrics()
        self.assertIn("cpu_percent", live)
        self.assertIn("ram_percent", live)

    def test_page_discovery(self):
        dummy_app = DummyApp(self.temp_path)
        pages_dir = Path(__file__).parent.parent / "pages"
        registry = PageRegistry(pages_dir, dummy_app)
        
        page_defs = registry.discover_pages()
        page_ids = [p.id for p in page_defs]
        
        self.assertIn("01_dashboard", page_ids)
        self.assertIn("02_automation_hub", page_ids)
        self.assertIn("03_api_tester", page_ids)
        self.assertIn("04_data_tools", page_ids)
        self.assertIn("05_widget_gallery", page_ids)
        self.assertIn("06_settings", page_ids)

    def test_error_boundary_on_broken_page(self):
        """Verify that a corrupted page does not crash the loader and returns error info."""
        # Create a mock pages directory with a broken page
        mock_pages = self.temp_path / "mock_pages"
        mock_pages.mkdir()
        
        broken_page_file = mock_pages / "99_broken_tool.py"
        broken_page_file.write_text("this is invalid python syntax %%% @@@ !!!")
        
        dummy_app = DummyApp(self.temp_path)
        registry = PageRegistry(mock_pages, dummy_app)
        defs = registry.discover_pages()
        
        self.assertEqual(len(defs), 1)
        broken_def = defs[0]
        self.assertEqual(broken_def.id, "99_broken_tool")
        self.assertIsNotNone(broken_def.error)
        self.assertIsNotNone(broken_def.traceback)

    def test_page_reload(self):
        """Verify that reloading pages multiple times works without parent package errors."""
        dummy_app = DummyApp(self.temp_path)
        pages_dir = Path(__file__).parent.parent / "pages"
        registry = PageRegistry(pages_dir, dummy_app)
        
        # Initial discovery
        defs = registry.discover_pages()
        self.assertTrue(len(defs) >= 6)
        
        # Reloading discovery
        defs_reloaded = registry.discover_pages()
        for p in defs_reloaded:
            self.assertIsNone(p.error)


if __name__ == "__main__":
    unittest.main()
