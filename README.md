# Startup Manager

A configurable startup script: runs a system health check, then launches your
daily apps - some one at a time, some all at once - and opens your favorite
websites in the browser. What launches is entirely controlled by one YAML
file, not the code.

## Features

- **Health check first** - CPU, memory, disk space, battery, and network
  reachability, logged before anything launches, with an optional Windows
  toast notification when a threshold is breached.
- **Sequential or parallel app launch** - control order per app in the config.
- **Config-driven** - add/remove/disable apps by editing `config/apps.yaml`,
  no code changes.
- **Browser favorites** - one config entry opens a whole list of sites.
- **Cross-platform groundwork** - health checks (via `psutil`) and app
  launching (via `subprocess`/`webbrowser`) already behave the same way on
  Windows and Linux; the only OS-specific bit is default file locations,
  isolated in `startup_manager/paths.py`, ready for a Linux pass later.
- **Ships as a Windows installer** - a compiled `.exe` plus an installer that
  can register it to run at login. A separate build mode seeds a generic
  template config instead of your personal one, safe to hand to anyone.

## Project layout

```
startup-manager/
  main.py                     entry point
  startup_manager/
    config.py                 loads + validates apps.yaml
    health.py                 CPU/memory/disk/battery/network checks
    launcher.py                sequential + parallel app launching, browser tabs
    logging_setup.py           file + console logging
    notifier.py                 Windows toast notifications for health warnings
    paths.py                   cross-platform config/log directory resolution
  config/
    apps.yaml                  your personal app list (gitignored - copy from the template)
    apps.template.yaml          generic starter config, the only one tracked in git
  installer/
    setup.iss                  Inno Setup installer script
  scripts/
    build_exe.ps1               builds the .exe and the installer
  requirements.txt
  USAGE.md                     full config reference, build/install/uninstall steps
```

## Quick start (run from source)

```powershell
pip install -r requirements.txt
copy config\apps.template.yaml config\apps.yaml
python main.py
```

`config/apps.yaml` is gitignored - it's where your real apps and sites go,
and it never leaves your machine. Edit it to match what you actually want.
See [USAGE.md](USAGE.md) for the full config reference, how to build the
`.exe`, and how to build the installer.

## Roadmap

- **Linux**: swap `paths.py`'s Windows branch for the XDG defaults (already
  stubbed in), add a systemd user unit or `.desktop` autostart entry in place
  of the Startup-folder shortcut, and a native package or AppImage build in
  place of PyInstaller/Inno Setup. `health.py` and `launcher.py` need no
  changes - `psutil`, `subprocess`, and `webbrowser` already work the same
  way on both OSes. `notifier.py` will need a Linux backend (e.g. shelling
  out to `notify-send`) since `win11toast` is Windows-only.
