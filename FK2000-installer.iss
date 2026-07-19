; ═══════════════════════════════════════════════════════════════════════════
;  FK-2000 Bilim Merkezi — Inno Setup installer skripti
;  ---------------------------------------------------------------------------
;  Onedir build-i (dist\FK2000_BilimMerkezi\) bir setup.exe-ä ýygnaýar.
;  Ulanyjy install edende faýllar Program Files-e BIR gezek göçürilýär —
;  soň programma DERREW açylýar (temp-e çykarylyş ýok → köne/i3-de doňmaýar).
;
;  Gurnamak: Inno Setup 6 (https://jrsoftware.org/isdl.php) → şu faýly aç →
;  Build → Compile.  Netije: installer_output\FK2000-BilimMerkezi-Setup.exe
; ═══════════════════════════════════════════════════════════════════════════

#define AppName "FK-2000 Bilim Merkezi"
#define AppVersion "1.0.0"
#define AppPublisher "Eziz Ysmailow"
#define AppExeName "FK2000_BilimMerkezi.exe"
#define SourceDir "dist\FK2000_BilimMerkezi"

[Setup]
; AppId — durnukly GUID (update/uninstall üçin üýtgemeli DÄL)
AppId={{8F3C1A54-6B2E-4D79-9C1F-0A1B2C3D4E5F}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\FK-2000 Bilim Merkezi
DefaultGroupName=FK-2000 Bilim Merkezi
DisableProgramGroupPage=yes
OutputDir=installer_output
OutputBaseFilename=FK2000-BilimMerkezi-Setup
SetupIconFile=exe_logo.ico
UninstallDisplayIcon={app}\{#AppExeName}
UninstallDisplayName={#AppName}
; Solid LZMA2 — 600MB papkany oňat gysýar (setup.exe kiçelýär)
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
; 64-bit maşynlarda Program Files (x86) däl-de doly Program Files ulan
ArchitecturesInstallIn64BitMode=x64compatible
; Programma-da, gaplanan WebView2 Runtime-da 64-bit — 32-bit Windows-da gurnama
ArchitecturesAllowed=x64compatible
; Köne kompýuterler-de işlesin — Windows 7 SP1+ rugsat (WebView2 barlagy aşakda)
MinVersion=6.1sp1

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "ru"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkedonce

[Files]
; Bütin onedir papkasyny rekursiw göçür (exe + _internal + ähli modul/maglumat)
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
; WebView2 Runtime — offline (Evergreen Standalone, Microsoft goly bilen).
; Diňe maşynda ýok bolsa çykarylýar we gurnalýar; soň öçürilýär.
; nocompression: faýlyň özi eýýäm gysylan — gaýtadan gysmak wagt ýitgisi.
Source: "vendor\MicrosoftEdgeWebView2RuntimeInstallerX64.exe"; DestDir: "{tmp}"; \
    Flags: deleteafterinstall nocompression; Check: not IsWebView2Installed

[Icons]
; Baş menýu — esasy (premium pywebview baş sahypa)
Name: "{group}\FK-2000 Bilim Merkezi"; Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\{#AppExeName}"
; Baş menýu — aýyryş
Name: "{group}\{cm:UninstallProgram,FK-2000 Bilim Merkezi}"; Filename: "{uninstallexe}"
; Iş stoly (opsional task)
Name: "{autodesktop}\FK-2000 Bilim Merkezi"; Filename: "{app}\{#AppExeName}"; IconFilename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
; 1) WebView2 Runtime (ýok bolsa) — programmadan ÖŇ, garaşyp gurnalýar.
;    Onsuz pywebview köne IE11-e geçýär: 3D sim/kabina açylmaýar, ekran doňýar.
Filename: "{tmp}\MicrosoftEdgeWebView2RuntimeInstallerX64.exe"; Parameters: "/silent /install"; \
    StatusMsg: "Microsoft Edge WebView2 Runtime gurnalýar (bir gezeklik)..."; \
    Check: not IsWebView2Installed; Flags: waituntilterminated

; 2) Install gutaranda «programmany aç» opsiýasy
Filename: "{app}\{#AppExeName}"; Description: "{cm:LaunchProgram,FK-2000 Bilim Merkezi}"; Flags: nowait postinstall skipifsilent

[Code]
{ ── WebView2 Runtime barlagy: programma üçin HÖKMANY (klassik interfeýs aýryldy).
     Ýok bolsa gaplanan Runtime gurnalýar; şowsuz bolsa ulanyja duýdurylýar. ── }
function IsWebView2Installed(): Boolean;
var
  pv: String;
begin
  Result := False;
  { HKLM (ähli ulanyjy üçin gurnalan) }
  if RegQueryStringValue(HKEY_LOCAL_MACHINE,
      'SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}',
      'pv', pv) then
    if (pv <> '') and (pv <> '0.0.0.0') then Result := True;
  { HKCU (diňe bir ulanyjy üçin) }
  if not Result then
    if RegQueryStringValue(HKEY_CURRENT_USER,
        'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}',
        'pv', pv) then
      if (pv <> '') and (pv <> '0.0.0.0') then Result := True;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    if not IsWebView2Installed() then
      MsgBox(
        'Üns beriň: Microsoft Edge WebView2 Runtime gurnalyp bilinmedi.' + #13#10#13#10 +
        'Bu programma işlemek üçin WebView2 Runtime HÖKMANY — onsuz baş sahypa,' + #13#10 +
        '3D simulýatorlar we interaktiw kabina açylmaýar.' + #13#10#13#10 +
        'Internet birikmesi bar ýerde WebView2 Runtime-y Microsoft-dan mugt' + #13#10 +
        'gurnaň, soň programmany täzeden açyň:' + #13#10 +
        'https://go.microsoft.com/fwlink/p/?LinkId=2124701',
        mbInformation, MB_OK);
  end;
end;
