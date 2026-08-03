"""Desktop toast notifications for health check warnings.

Windows-only for now (win11toast, native WinRT toasts). Isolated behind
this notify() function, same pattern as paths.py, so a Linux backend
(e.g. notify-send) can be added later without touching call sites.
Never raises - a failed notification should not abort a startup run.
"""
import logging
import platform

logger = logging.getLogger("startup_manager")

_SUPPORTED = platform.system() == "Windows"

if _SUPPORTED:
    try:
        from win11toast import notify as _win_notify
    except ImportError:
        _SUPPORTED = False


def notify(title: str, message: str) -> None:
    if not _SUPPORTED:
        logger.debug("Desktop notifications not supported on this platform; skipping.")
        return
    try:
        _win_notify(title, message, app_id="Startup Manager")
    except Exception as e:
        logger.warning(f"Failed to show desktop notification: {e}")
