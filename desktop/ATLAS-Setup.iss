[Setup]
AppId={{D31B4B1D-5A91-4C18-9A45-A71A52026040}}
AppName=ATLAS Independent Financial Workstation
AppVersion=0.4.0
AppPublisher=ATLAS
DefaultDirName={autopf}\ATLAS
DefaultGroupName=ATLAS
OutputDir=..\dist
OutputBaseFilename=ATLAS-Setup-0.4.0
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64

[Files]
Source: "..\dist\ATLAS\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\ATLAS"; Filename: "{app}\ATLAS.exe"
Name: "{autodesktop}\ATLAS"; Filename: "{app}\ATLAS.exe"

[Run]
Filename: "{app}\ATLAS.exe"; Description: "Abrir ATLAS"; Flags: postinstall nowait skipifsilent
