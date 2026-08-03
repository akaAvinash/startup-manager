"""System health checks: CPU, memory, disk, battery, network.

Uses psutil, which already abstracts Windows/Linux/Mac, so this module
needs no platform branching of its own beyond the default disk path.
"""
import platform
import socket
from dataclasses import dataclass, field
from typing import Optional

import psutil

DEFAULT_THRESHOLDS = {
    "cpu_percent_max": 90,
    "memory_percent_max": 90,
    "disk_percent_max": 90,
    "disk_path": "C:\\" if platform.system() == "Windows" else "/",
    "battery_percent_min": 20,
    "check_network": True,
    "network_host": "8.8.8.8",
    "network_port": 53,
    "network_timeout": 2.0,
}


@dataclass
class HealthResult:
    ok: bool
    warnings: list = field(default_factory=list)
    details: dict = field(default_factory=dict)


def check_network(host: str, port: int, timeout: float) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def run_health_check(thresholds: Optional[dict] = None) -> HealthResult:
    cfg = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
    warnings = []
    details = {}

    cpu = psutil.cpu_percent(interval=1)
    details["cpu_percent"] = cpu
    if cpu >= cfg["cpu_percent_max"]:
        warnings.append(f"CPU usage high: {cpu:.0f}% (threshold {cfg['cpu_percent_max']}%)")

    mem = psutil.virtual_memory()
    details["memory_percent"] = mem.percent
    if mem.percent >= cfg["memory_percent_max"]:
        warnings.append(f"Memory usage high: {mem.percent:.0f}% (threshold {cfg['memory_percent_max']}%)")

    try:
        disk = psutil.disk_usage(cfg["disk_path"])
        details["disk_percent"] = disk.percent
        details["disk_free_gb"] = round(disk.free / (1024**3), 1)
        if disk.percent >= cfg["disk_percent_max"]:
            warnings.append(
                f"Disk usage high on {cfg['disk_path']}: {disk.percent:.0f}% "
                f"({details['disk_free_gb']} GB free)"
            )
    except OSError as e:
        warnings.append(f"Could not check disk usage for {cfg['disk_path']}: {e}")

    battery = psutil.sensors_battery()
    if battery is not None:
        details["battery_percent"] = battery.percent
        details["power_plugged"] = battery.power_plugged
        if not battery.power_plugged and battery.percent <= cfg["battery_percent_min"]:
            warnings.append(f"Battery low: {battery.percent:.0f}% and not plugged in")

    if cfg["check_network"]:
        net_ok = check_network(cfg["network_host"], cfg["network_port"], cfg["network_timeout"])
        details["network_ok"] = net_ok
        if not net_ok:
            warnings.append(f"Network check failed (could not reach {cfg['network_host']}:{cfg['network_port']})")

    return HealthResult(ok=len(warnings) == 0, warnings=warnings, details=details)
