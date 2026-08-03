"""Load and validate the apps.yaml configuration file."""
from pathlib import Path
from typing import Any

import yaml


class ConfigError(Exception):
    pass


def load_config(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ConfigError(
            f"Config file not found: {path}\n"
            "Copy config/apps.template.yaml to config/apps.yaml and edit it, or pass --config <path>."
        )

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    data.setdefault("health_check", {})
    data.setdefault("apps", [])

    for i, entry in enumerate(data["apps"]):
        if "name" not in entry:
            raise ConfigError(f"apps[{i}] is missing required field 'name'")
        if entry.get("type") == "browser":
            if "urls" not in entry:
                raise ConfigError(f"apps[{i}] ('{entry['name']}') has type 'browser' but no 'urls'")
        elif "command" not in entry:
            raise ConfigError(f"apps[{i}] ('{entry['name']}') is missing required field 'command'")

    return data
