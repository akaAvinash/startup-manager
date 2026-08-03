"""Launches configured apps - sequentially or as a parallel batch - plus browser favorites.

App launches on Windows/Linux are already non-blocking (subprocess.Popen
returns immediately), so the thread pool here isn't for speed - it's so one
hung or misconfigured entry can't stall the rest, and each failure is caught
and logged per app instead of aborting the whole run.
"""
import logging
import subprocess
import time
import webbrowser
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger("startup_manager")


def _launch_browser(entry: dict) -> bool:
    urls = entry.get("urls", [])
    if not urls:
        logger.warning(f"[{entry['name']}] no urls configured, skipping")
        return False
    try:
        webbrowser.open_new(urls[0])
        for url in urls[1:]:
            webbrowser.open_new_tab(url)
        logger.info(f"[{entry['name']}] opened {len(urls)} site(s)")
        return True
    except Exception as e:
        logger.error(f"[{entry['name']}] failed to open browser sites: {e}")
        return False


def _launch_command(entry: dict) -> bool:
    command = entry["command"]
    args = entry.get("args", [])
    try:
        subprocess.Popen([command, *args], shell=False)
        logger.info(f"[{entry['name']}] launched: {command} {' '.join(args)}".strip())
        return True
    except (OSError, FileNotFoundError) as e:
        logger.error(f"[{entry['name']}] failed to launch '{command}': {e}")
        return False


def run_entry(entry: dict) -> bool:
    if entry.get("type") == "browser":
        return _launch_browser(entry)
    return _launch_command(entry)


def _enabled(entry: dict) -> bool:
    return entry.get("enabled", True)


def run_sequential_group(apps: list) -> None:
    for entry in apps:
        if not _enabled(entry) or entry.get("mode", "parallel") != "sequential":
            continue
        run_entry(entry)
        delay = entry.get("delay_after", 2)
        if delay:
            time.sleep(delay)


def run_parallel_group(apps: list) -> None:
    batch = [e for e in apps if _enabled(e) and e.get("mode", "parallel") == "parallel"]
    if not batch:
        return
    with ThreadPoolExecutor(max_workers=len(batch)) as pool:
        futures = [pool.submit(run_entry, entry) for entry in batch]
        for f in futures:
            f.result()
