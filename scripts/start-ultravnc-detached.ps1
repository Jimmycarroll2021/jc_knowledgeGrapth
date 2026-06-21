[CmdletBinding()]
param(
    [int]$Port = 5900,
    [int]$ReadyTimeoutSeconds = 15
)

$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
$startScript = Join-Path $repoRoot 'scripts\start-ultravnc-portable.ps1'

if (-not (Test-Path -LiteralPath $startScript)) {
    throw "UltraVNC launcher script not found at $startScript."
}

$quotedStartScript = '"' + $startScript + '"'
$commandLine = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -File ' + $quotedStartScript
try {
    $result = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
        CommandLine = $commandLine
    }
}
catch {
    throw 'Win32_Process.Create was denied. Run this script from the real logged-in desktop session without sandbox restrictions.'
}

if ($result.ReturnValue -ne 0) {
    throw "Win32_Process.Create failed with code $($result.ReturnValue)."
}

$deadline = (Get-Date).AddSeconds($ReadyTimeoutSeconds)
do {
    $client = $null
    try {
        $client = New-Object System.Net.Sockets.TcpClient
        $connect = $client.BeginConnect('127.0.0.1', $Port, $null, $null)
        if ($connect.AsyncWaitHandle.WaitOne(500) -and $client.Connected) {
            Write-Host "Detached UltraVNC launcher started successfully on TCP $Port."
            return
        }
    }
    catch {
        Start-Sleep -Milliseconds 500
    }
    finally {
        if ($client) {
            $client.Dispose()
        }
    }
} while ((Get-Date) -lt $deadline)

throw "Detached UltraVNC launcher did not open TCP $Port within $ReadyTimeoutSeconds seconds."
