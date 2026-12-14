#define MyAppName "NORTHFOX"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "NORTHFOX"
#define MyAppExeName "NORTHFOX.exe"

[Setup]
AppId={{8F9D3A21-2D6A-4C5F-9C3B-1A6F8E2B7D40}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\NORTHFOX
DefaultGroupName=NORTHFOX
UninstallDisplayIcon={app}\{#MyAppExeName}
OutputDir=Output
OutputBaseFilename=NORTHFOX_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin

[Files]
Source: "dist\NORTHFOX\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\NORTHFOX"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\NORTHFOX"; Filename: "{app}\{#MyAppExeName}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Запустить NORTHFOX"; Flags: postinstall nowait skipifsilent
