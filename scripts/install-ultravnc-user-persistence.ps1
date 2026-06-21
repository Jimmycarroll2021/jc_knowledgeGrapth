[CmdletBinding()]
param(
    [switch]$LaunchNow
)

$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
$detachedLauncher = Join-Path $repoRoot 'scripts\start-ultravnc-detached.ps1'
$startupScript = Join-Path $repoRoot 'system\remote-desktop\start-aidesktop.cmd'
$startupFolder = Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\Startup'
$startupLauncherPath = Join-Path $startupFolder 'KnowledgeGraph UltraVNC.cmd'

if (-not (Test-Path -LiteralPath $detachedLauncher)) {
    throw "Detached launcher not found at $detachedLauncher."
}

if (-not (Test-Path -LiteralPath $startupScript)) {
    throw "Startup launcher not found at $startupScript."
}

try {
    $startupLauncher = @"
@echo off
cd /d $repoRoot
call "$startupScript"
"@
    Set-Content -LiteralPath $startupLauncherPath -Value $startupLauncher -Encoding ASCII
}
catch {
    throw 'Writing Startup-folder persistence was denied. Run this script from the real logged-in desktop session without sandbox restrictions.'
}

Write-Host "Configured Startup-folder persistence: $startupLauncherPath"

if ($LaunchNow) {
    try {
        & $detachedLauncher
    }
    catch {
        & $startupScript
    }
}
