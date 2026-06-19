[Setup]
AppName=FK-2000 Bilim Merkezi
AppVersion=1.0.0
AppPublisher=Eziz Ysmailow (ADU)
DefaultDirName={autopf}\FK-2000 Bilim Merkezi
DefaultGroupName=FK-2000 Bilim Merkezi
OutputBaseFilename=FK2000_Setup
Compression=lzma2/ultra64
SolidCompression=yes
SetupIconFile=exe_logo.ico
UninstallDisplayIcon={app}\FK2000_BilimMerkezi.exe
PrivilegesRequired=admin
DisableWelcomePage=no
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
; Programmamyzyň Portable exe faýly
Source: "dist\FK2000_BilimMerkezi.exe"; DestDir: "{app}"; Flags: ignoreversion
; Ikonka faýly
Source: "app_icon.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; Start menýu ikonkasy
Name: "{group}\FK-2000 Bilim Merkezi"; Filename: "{app}\FK2000_BilimMerkezi.exe"; IconFilename: "{app}\app_icon.ico"
; Start menýuda Uninstall (Aýyrmak) opsiýasy
Name: "{group}\Aýyrmak (Uninstall)"; Filename: "{uninstallexe}"
; Ekrana (Desktop) ikonka
Name: "{autodesktop}\FK-2000 Bilim Merkezi"; Filename: "{app}\FK2000_BilimMerkezi.exe"; IconFilename: "{app}\app_icon.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\FK2000_BilimMerkezi.exe"; Description: "{cm:LaunchProgram,FK-2000 Bilim Merkezi}"; Flags: nowait postinstall skipifsilent
