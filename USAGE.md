# Usage

## Running from source

```powershell
pip install -r requirements.txt
copy config\apps.template.yaml config\apps.yaml
python main.py
```

`config/apps.yaml` is gitignored (it holds your real apps and machine paths,
never committed) - the copy step above only needs to happen once, or after a
fresh clone. Edit `apps.yaml` freely after that; git will never see it.

Optional flag:

```powershell
python main.py --config C:\path\to\other-apps.yaml
```

Logs are written to `logs\startup_YYYY-MM-DD.log` next to the project when
run from source, or to `%LOCALAPPDATA%\StartupManager\logs\` when run as the
installed `.exe`.

## Configuring apps.yaml

```yaml
health_check:
  enabled: true            # set false to skip the health check entirely
  block_on_failure: false  # true = don't launch apps if a threshold is breached
  notify_on_warning: true  # show a Windows toast when a threshold is breached
  thresholds:
    cpu_percent_max: 90
    memory_percent_max: 90
    disk_percent_max: 90
    disk_path: "C:\\"       # drive/path to check free space on
    battery_percent_min: 20
    check_network: true
    network_host: "8.8.8.8"
    network_port: 53

apps:
  - name: "Display name"
    enabled: true           # false = keep the entry but skip it
    mode: sequential        # "sequential" or "parallel", see below
    command: "notepad.exe"  # must be on PATH, or a full path
    args: []                 # optional command-line arguments
    delay_after: 2           # sequential only: seconds to wait before the next app

  - name: "Browser Favorites"
    mode: parallel
    type: browser             # marks this as a browser-favorites entry
    urls:
      - "https://github.com"
      - "https://your-other-site.example"
```

**sequential vs parallel:** every `sequential` entry launches first, in the
order it appears in the file, waiting `delay_after` seconds between each -
use this for anything you want ready before other things start (e.g. a VPN
client). Every `parallel` entry then launches together as one batch. Apps
already launch without blocking on Windows/Linux either way (`subprocess.Popen`
returns immediately) - the parallel batch exists so one hung or misconfigured
entry can't stall the rest, and each failure is caught and logged per app
instead of aborting the run.

**Finding the right `command` value:** if you can type it in a terminal and it
opens the app, it'll work here. For Store/UWP apps, or anything not on PATH,
use the full path to the `.exe` instead.

**Health warning notifications:** when `notify_on_warning` is true (the
default) and a threshold is breached, you'll get a Windows toast in addition
to the log entry - useful once the console is hidden (see `--windowed`
below) and you'd otherwise have no way to notice a warning without opening
the log file. Set it to `false` to log warnings silently instead. This uses
`win11toast`, which is Windows-only; on any other platform it's skipped
automatically (logged at debug level, never raises).

## Building the standalone .exe

```powershell
pip install pyinstaller
pyinstaller --onefile --name StartupManager main.py
```

The compiled exe is written to `dist\StartupManager.exe`. In frozen mode it
looks for its config at `%LOCALAPPDATA%\StartupManager\apps.yaml` - copy
`config\apps.yaml` there yourself, or let the installer do it (below).

Console output is visible by default so you can confirm it's working. Once
you're happy with it, add `--windowed` to the PyInstaller command to hide the
console for silent runs at login (you'll then rely on the log file instead of
console output).

`scripts\build_exe.ps1` runs the steps above for you, and continues on to the
installer if Inno Setup is available (see below).

## Building the installer

Requires [Inno Setup](https://jrsoftware.org/isinfo.php) (free, official
site) - install it once, then:

```powershell
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer\setup.iss
```

This produces `installer\dist_installer\StartupManagerSetup.exe`, which:

- Installs the app for the current user only (no admin rights needed)
- Copies `config\apps.yaml` to `%LOCALAPPDATA%\StartupManager\apps.yaml` on
  first install only - reinstalling/upgrading later won't overwrite your edits
- Offers an opt-in checkbox during install to add a shortcut to your Startup
  folder, so it runs automatically at every login
- Registers a normal Windows uninstaller entry

### Building a shareable installer for someone else

`config\apps.yaml` is *your* personal config - if it has real paths specific
to your machine (usernames, custom install locations), sharing that installer
as-is means those entries silently fail to launch for the recipient. Build
from `config\apps.template.yaml` (generic, works on any Windows PC) instead by
overriding two preprocessor values:

```powershell
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" "/DSeedConfigFile=apps.template.yaml" "/DOutputBaseName=StartupManagerSetup-Template" installer\setup.iss
```

This produces `installer\dist_installer\StartupManagerSetup-Template.exe` -
that's the one safe to hand to anyone; it seeds the generic template instead
of your personal config, and everything else (per-user install, optional
startup shortcut, uninstaller) behaves identically. `scripts\build_exe.ps1
-Shared` runs this for you.

## Uninstalling

Use "Add or Remove Programs" -> Startup Manager, or run the `unins000.exe`
in the install directory. This removes the Startup-folder shortcut and the
app itself; your `apps.yaml` and logs in `%LOCALAPPDATA%\StartupManager` are
left in place (delete that folder manually for a full wipe).

## Troubleshooting

- **App doesn't launch, no error in the log:** check `command` is spelled
  exactly as it would be typed in a terminal, or use a full path instead.
- **Windows warns the exe is from an "unknown publisher":** expected for an
  unsigned personal tool - click "More info" -> "Run anyway". Code signing
  needs a paid certificate and is out of scope here.
- **Console window flashes at login and you don't want it:** rebuild with
  `--windowed` (see above) and check the log file instead of the console.
- **`ModuleNotFoundError` when running from source:** your `python` and `pip`
  may resolve to different installs if you have more than one Python on PATH
  (e.g. Anaconda alongside python.org). Run `pip install -r requirements.txt`
  using the same interpreter you run the script with, e.g.
  `python -m pip install -r requirements.txt`.
- **No toast appears even though a warning was logged:** check Windows'
  Focus Assist / notification settings aren't suppressing app notifications,
  and that `notify_on_warning` is `true` in `apps.yaml`. The log file is
  always the source of truth regardless of whether the toast displays.
