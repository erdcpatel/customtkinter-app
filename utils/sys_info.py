import platform
import os
import sys
from typing import Dict, Any

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


def get_system_overview() -> Dict[str, Any]:
    """Return dictionary with static and dynamic system specs."""
    info = {
        "os": platform.system(),
        "os_release": platform.release(),
        "os_version": platform.version(),
        "architecture": platform.machine(),
        "processor": platform.processor() or platform.machine(),
        "python_version": platform.python_version(),
        "python_path": sys.executable,
        "cpu_percent": 0.0,
        "cpu_count_logical": os.cpu_count() or 1,
        "cpu_count_physical": os.cpu_count() or 1,
        "ram_total_gb": 0.0,
        "ram_used_gb": 0.0,
        "ram_percent": 0.0,
        "disk_total_gb": 0.0,
        "disk_used_gb": 0.0,
        "disk_percent": 0.0,
    }

    if HAS_PSUTIL:
        try:
            info["cpu_percent"] = psutil.cpu_percent(interval=None)
            info["cpu_count_physical"] = psutil.cpu_count(logical=False) or info["cpu_count_logical"]
            
            mem = psutil.virtual_memory()
            info["ram_total_gb"] = round(mem.total / (1024 ** 3), 2)
            info["ram_used_gb"] = round(mem.used / (1024 ** 3), 2)
            info["ram_percent"] = mem.percent

            disk = psutil.disk_usage(os.path.abspath(os.sep))
            info["disk_total_gb"] = round(disk.total / (1024 ** 3), 2)
            info["disk_used_gb"] = round(disk.used / (1024 ** 3), 2)
            info["disk_percent"] = disk.percent
        except Exception:
            pass

    return info


def get_live_metrics() -> Dict[str, float]:
    """Fast sampling of CPU and RAM percentages for dashboard timers."""
    metrics = {"cpu_percent": 0.0, "ram_percent": 0.0, "disk_percent": 0.0}
    if HAS_PSUTIL:
        try:
            metrics["cpu_percent"] = psutil.cpu_percent(interval=None)
            metrics["ram_percent"] = psutil.virtual_memory().percent
            metrics["disk_percent"] = psutil.disk_usage(os.path.abspath(os.sep)).percent
        except Exception:
            pass
    return metrics
