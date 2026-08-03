"""Entry point: run health check, then launch configured apps."""
import argparse
import sys
from pathlib import Path

from startup_manager import paths
from startup_manager.config import ConfigError, load_config
from startup_manager.health import run_health_check
from startup_manager.launcher import run_parallel_group, run_sequential_group
from startup_manager.logging_setup import setup_logging
from startup_manager.notifier import notify


def parse_args():
    parser = argparse.ArgumentParser(description="Startup Manager: health check + app launcher")
    parser.add_argument("--config", type=Path, default=None, help="Path to apps.yaml (overrides default location)")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config_path = args.config or paths.default_config_path()
    logger = setup_logging(paths.default_log_dir())

    logger.info("=== Startup Manager run beginning ===")
    logger.info(f"Config: {config_path}")

    try:
        config = load_config(config_path)
    except ConfigError as e:
        logger.error(str(e))
        return 1

    health_cfg = config["health_check"]
    if health_cfg.get("enabled", True):
        result = run_health_check(health_cfg.get("thresholds"))
        logger.info(f"Health check details: {result.details}")
        for warning in result.warnings:
            logger.warning(warning)
        if result.warnings and health_cfg.get("notify_on_warning", True):
            notify("Startup Manager - Health Warning", "\n".join(result.warnings))
        if not result.ok and health_cfg.get("block_on_failure", False):
            logger.error("Health check failed and block_on_failure is true; not launching apps.")
            return 1
    else:
        logger.info("Health check disabled in config.")

    apps = config["apps"]
    run_sequential_group(apps)
    run_parallel_group(apps)

    logger.info("=== Startup Manager run complete ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
