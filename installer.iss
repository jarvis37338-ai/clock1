[Setup]
AppName=AquaClock
AppVersion=1.0
DefaultDirName={autopf}\AquaClock
DefaultGroupName=AquaClock
PrivilegesRequired=lowest
OutputBaseFilename=AquaClockSetup
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\AquaClock.exe
[Files]
Source: "dist\AquaClock.exe"; DestDir: "{app}"
[Icons]
Name: "{group}\AquaClock"; Filename: "{app}\AquaClock.exe"
Name: "{autodesktop}\AquaClock"; Filename: "{app}\AquaClock.exe"
[Run]
Filename: "{app}\AquaClock.exe"; Flags: nowait postinstall skipifsilent
