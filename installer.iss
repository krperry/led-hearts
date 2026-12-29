; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{8FC926E2-A9AC-5A1C-87F4-4C49A1FE4771}
AppName=LED Hearts
AppVersion={#AppVersion}
AppVerName=LED Hearts {#AppVersion}
DefaultDirName={autopf}\LED Hearts
DefaultGroupName=LED Hearts
DisableProgramGroupPage=yes
; Installs for the current user, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=dist
OutputBaseFilename=LEDHeartsSetup-{#AppVersion}
UninstallDisplayIcon={app}\LEDHearts.exe
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"

[InstallDelete]
; Clear the old version's libraries when upgrading.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\LEDHearts\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\LED Hearts"; Filename: "{app}\LEDHearts.exe"
Name: "{autodesktop}\LED Hearts"; Filename: "{app}\LEDHearts.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDHearts.exe"; Description: "&Play LED Hearts now"; Flags: nowait postinstall skipifsilent
