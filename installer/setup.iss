#define MyAppName "Startup Manager"
#define MyAppVersion "1.0.0"
#define MyAppExeName "StartupManager.exe"

; Override from the command line to build the generic shareable variant:
;   ISCC.exe /DSeedConfigFile=apps.template.yaml /DOutputBaseName=StartupManagerSetup-Template installer\setup.iss
; Default (no overrides) seeds your own personal config/apps.yaml.
#ifndef SeedConfigFile
  #define SeedConfigFile "apps.yaml"
#endif
#ifndef OutputBaseName
  #define OutputBaseName "StartupManagerSetup"
#endif

[Setup]
AppId={{011EFCC1-82B4-472E-A74D-2B29E3A376E6}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\StartupManager
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=dist_installer
OutputBaseFilename={#OutputBaseName}
Compression=lzma
SolidCompression=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "startup"; Description: "Run {#MyAppName} automatically when I log in"; Flags: unchecked

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\config\{#SeedConfigFile}"; DestDir: "{localappdata}\StartupManager"; DestName: "apps.yaml"; Flags: onlyifdoesntexist uninsneveruninstall

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{userstartup}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: startup

[UninstallDelete]
Type: filesandordirs; Name: "{localappdata}\StartupManager\logs"
