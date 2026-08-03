"""Cross-platform path helpers for user data (config, logs).

Windows and Linux need different base directories for per-user writable
data; this is the one place that split lives so the rest of the codebase
stays platform-agnostic.
"""
import os
import platform
import sys
from pathlib import Path


def is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def app_root() -> Path:
    """Directory containing the running script or frozen executable."""
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def user_data_dir() -> Path:
    """Per-user writable directory for config + logs (installed/frozen mode)."""
    system = platform.system()
    if system == "Windows":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        return base / "StartupManager"
    base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "startup-manager"


def default_config_path() -> Path:
    if is_frozen():
        return user_data_dir() / "apps.yaml"
    return app_root() / "config" / "apps.yaml"


def default_log_dir() -> Path:
    if is_frozen():
        return user_data_dir() / "logs"
    return app_root() / "logs"
