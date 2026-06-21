[CmdletBinding(DefaultParameterSetName = 'LocalManaged')]
param(
    [Parameter(Mandatory = $true)]
    [string]$Hostname,

    [string]$TunnelName = 'desktop-portal',

    [string]$LocalServiceUrl = 'http://localhost:8080',

    [switch]$PartialZone,

    [Parameter(ParameterSetName = 'LocalManaged')]
    [switch]$RunLogin,

    [Parameter(ParameterSetName = 'RemoteManaged', Mandatory = $true)]
    [string]$TunnelToken
)

$ErrorActionPreference = 'Stop'

function Test-Administrator {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Get-CloudflaredPath {
    $command = Get-Command cloudflared -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }

    $defaultPath = 'C:\Program Files (x86)\cloudflared\cloudflared.exe'
    if (Test-Path -LiteralPath $defaultPath) {
        return $defaultPath
    }

    throw 'cloudflared.exe was not found.'
}

function Write-CloudflaredConfig {
    param(
        [string]$Path,
        [string]$TunnelId,
        [string]$CredentialsFile,
        [string]$Hostname,
        [string]$LocalServiceUrl
    )

    $config = @"
tunnel: $TunnelId
credentials-file: $CredentialsFile
ingress:
  - hostname: $Hostname
    service: $LocalServiceUrl
  - service: http_status:404
"@

    Set-Content -LiteralPath $Path -Value $config -Encoding UTF8
}

function Get-ManualCnameTarget {
    param([string]$Hostname)
    return "$Hostname.cdn.cloudflare.net"
}

if (-not (Test-Administrator)) {
    throw 'Run this script from an elevated PowerShell session.'
}

$cloudflaredPath = Get-CloudflaredPath

if ($PSCmdlet.ParameterSetName -eq 'RemoteManaged') {
    & $cloudflaredPath service install $TunnelToken
    Start-Service -Name cloudflared
    Write-Host 'Installed cloudflared as a service using the provided tunnel token.'
    Write-Host "Ensure the remotely-managed tunnel routes $Hostname to $LocalServiceUrl and is protected by Cloudflare Access."
    exit 0
}

$userConfigRoot = Join-Path $env:USERPROFILE '.cloudflared'
$originCertPath = Join-Path $userConfigRoot 'cert.pem'
$programDataRoot = Join-Path $env:ProgramData 'cloudflared'
$serviceConfigPath = Join-Path $programDataRoot 'config.yml'

if (-not (Test-Path -LiteralPath $originCertPath)) {
    if (-not $RunLogin) {
        throw "No Cloudflare origin certificate was found at $originCertPath. Re-run with -RunLogin to authenticate cloudflared."
    }

    & $cloudflaredPath tunnel login
}

$existingTunnelJson = $null
& $cloudflaredPath tunnel list 2>$null | ForEach-Object {
    if ($_ -match '^\s*([0-9a-f-]{36})\s+' + [regex]::Escape($TunnelName) + '\s') {
        $existingTunnelJson = Join-Path $userConfigRoot "$($matches[1]).json"
    }
}

if ($existingTunnelJson) {
    $tunnelId = [System.IO.Path]::GetFileNameWithoutExtension($existingTunnelJson)
}
else {
    $createOutput = & $cloudflaredPath tunnel create $TunnelName
    $tunnelId = (($createOutput | Select-String -Pattern '([0-9a-f-]{36})').Matches.Value | Select-Object -First 1)
    if (-not $tunnelId) {
        throw 'Unable to determine the tunnel ID that was created.'
    }
}

$credentialsSourcePath = Join-Path $userConfigRoot "$tunnelId.json"
if (-not (Test-Path -LiteralPath $credentialsSourcePath)) {
    throw "Tunnel credentials were not found at $credentialsSourcePath."
}

New-Item -ItemType Directory -Force -Path $programDataRoot | Out-Null
$credentialsDestinationPath = Join-Path $programDataRoot "$tunnelId.json"
Copy-Item -LiteralPath $credentialsSourcePath -Destination $credentialsDestinationPath -Force
Write-CloudflaredConfig -Path $serviceConfigPath -TunnelId $tunnelId -CredentialsFile $credentialsDestinationPath -Hostname $Hostname -LocalServiceUrl $LocalServiceUrl

if (-not $PartialZone) {
    & $cloudflaredPath tunnel route dns $TunnelName $Hostname | Out-Null
}
& $cloudflaredPath tunnel ingress validate --config $serviceConfigPath | Out-Null

$cloudflaredService = Get-Service -Name cloudflared -ErrorAction SilentlyContinue
if ($cloudflaredService) {
    Stop-Service -Name cloudflared -Force -ErrorAction SilentlyContinue
    & $cloudflaredPath service uninstall | Out-Null
}

& $cloudflaredPath service install | Out-Null
Start-Service -Name cloudflared

Write-Host "Cloudflare Tunnel is running for $Hostname."
if ($PartialZone) {
    Write-Host "Create this DNS record at your current authoritative DNS provider:"
    Write-Host "CNAME $Hostname -> $(Get-ManualCnameTarget -Hostname $Hostname)"
}
Write-Host 'Create or update a Cloudflare Access self-hosted application for the same hostname and require MFA.'
