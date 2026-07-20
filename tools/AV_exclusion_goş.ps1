# ============================================================
#  FK-2000 — Antivirus exclusion (aýyrma) goşmak
#  ADMIN hökmünde işlet: faýla sag-klik -> "Run with PowerShell"
#  ýa-da admin PowerShell-de:  powershell -ExecutionPolicy Bypass -File "AV_exclusion_goş.ps1"
# ============================================================

$ErrorActionPreference = 'Stop'
# Repo köki — bu skript tools/ içinde, şoňa görä bir ýokary (portable, berk ýol ýok)
$proj = Split-Path -Parent $PSScriptRoot

# Admin barlagy
$id = [System.Security.Principal.WindowsIdentity]::GetCurrent()
$isAdmin = (New-Object System.Security.Principal.WindowsPrincipal($id)).IsInRole(
    [System.Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "!!! ADMIN gerek. Faýla sag-klik -> 'Run as administrator'." -ForegroundColor Red
    Read-Host "Çykmak üçin Enter bas"
    exit 1
}

$paths = @(
    $proj,
    "$proj\dist",
    "$proj\build",
    "$proj\dist\FK2000_BilimMerkezi.exe",
    "$proj\.venv"
)

# ---- Windows Defender ----
try {
    foreach ($p in $paths) {
        Add-MpPreference -ExclusionPath $p -ErrorAction Stop
        Write-Host "Defender exclusion goşuldy: $p" -ForegroundColor Green
    }
    Add-MpPreference -ExclusionProcess "FK2000_BilimMerkezi.exe" -ErrorAction SilentlyContinue
    Add-MpPreference -ExclusionProcess "python.exe" -ErrorAction SilentlyContinue
    Write-Host "`nDefender taýýar." -ForegroundColor Green
} catch {
    Write-Host "Defender exclusion bolmady (belki Defender öçük / Kaspersky işjeň): $($_.Exception.Message)" -ForegroundColor Yellow
}

Write-Host "`n--- KASPERSKY ---" -ForegroundColor Cyan
Write-Host "Kaspersky aýyrmalary buýruk bilen goşulmaýar (öz-goragy bar)."
Write-Host "Kaspersky penjiresinden el bilen goşmaly (aşakdaky ädimler)."
Read-Host "`nÇykmak üçin Enter bas"
