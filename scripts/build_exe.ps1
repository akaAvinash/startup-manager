# Builds the standalone .exe, then the installer if Inno Setup is available.
# Pass -Shared to build the generic template variant (safe to hand to anyone)
# instead of the personal variant seeded from your own config/apps.yaml.
param(
    [switch]$Shared
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

Write-Host "Installing build dependencies..."
python -m pip install -r "$root\requirements.txt"
python -m pip install pyinstaller

Write-Host "Building StartupManager.exe..."
Push-Location $root
pyinstaller --onefile --name StartupManager main.py
Pop-Location

$iscc = Get-Command ISCC -ErrorAction SilentlyContinue
if (-not $iscc) {
    $candidate = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
    if (Test-Path $candidate) { $iscc = $candidate }
}

if ($iscc) {
    Write-Host "Building installer..."
    if ($Shared) {
        & $iscc "/DSeedConfigFile=apps.template.yaml" "/DOutputBaseName=StartupManagerSetup-Template" "$root\installer\setup.iss"
        Write-Host "Installer output: $root\installer\dist_installer\StartupManagerSetup-Template.exe"
    } else {
        & $iscc "$root\installer\setup.iss"
        Write-Host "Installer output: $root\installer\dist_installer\StartupManagerSetup.exe"
    }
} else {
    Write-Host "Inno Setup not found - skipping installer build."
    Write-Host "Install it from https://jrsoftware.org/isinfo.php, then re-run this script."
    Write-Host "Standalone exe is ready at: $root\dist\StartupManager.exe"
}
