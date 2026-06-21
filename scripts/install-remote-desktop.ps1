[CmdletBinding()]
param(
    [int]$GuacamolePort = 8080,
    [string]$PortalUsername = 'portaladmin',
    [switch]$DisableSleepOnAc = $true
)

$ErrorActionPreference = 'Stop'

function Test-Administrator {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function New-RandomPassword {
    param([int]$Length = 32)

    $alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@$%*_-+='
    $bytes = New-Object byte[] $Length
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $rng.GetBytes($bytes)
    }
    finally {
        $rng.Dispose()
    }

    $builder = New-Object System.Text.StringBuilder
    foreach ($byte in $bytes) {
        [void]$builder.Append($alphabet[$byte % $alphabet.Length])
    }

    return $builder.ToString()
}

function Wait-ForDocker {
    param(
        [string]$DockerDesktopPath,
        [int]$Attempts = 60,
        [int]$DelaySeconds = 2
    )

    for ($attempt = 1; $attempt -le $Attempts; $attempt++) {
        & docker version --format '{{.Server.Version}}' 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) {
            return
        }

        if ($attempt -eq 10 -and (Test-Path -LiteralPath $DockerDesktopPath)) {
            Start-Process -FilePath $DockerDesktopPath | Out-Null
        }

        Start-Sleep -Seconds $DelaySeconds
    }

    throw 'Docker did not become ready in time.'
}

function Register-UltraVncLauncherTask {
    param(
        [string]$TaskName,
        [string]$TaskXmlPath
    )

    if (-not (Test-Path -LiteralPath $TaskXmlPath)) {
        throw "UltraVNC task XML was not found at $TaskXmlPath."
    }

    & schtasks.exe /Create /TN $TaskName /XML $TaskXmlPath /F | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "Could not register scheduled task $TaskName."
    }

    & schtasks.exe /Run /TN $TaskName | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "Could not start scheduled task $TaskName."
    }
}

$repoRoot = Split-Path -Parent $PSScriptRoot
$stackRoot = Join-Path $repoRoot 'system\remote-desktop'
$guacamoleRoot = Join-Path $stackRoot 'guacamole'
$secretsRoot = Join-Path $stackRoot 'secrets'
$ultraVncRoot = Join-Path $stackRoot 'ultravnc-portable'
$ultraVncStartScript = Join-Path $repoRoot 'scripts\start-ultravnc-portable.ps1'
$ultraVncPersistenceScript = Join-Path $repoRoot 'scripts\install-ultravnc-user-persistence.ps1'
$ultraVncTaskXmlPath = Join-Path $stackRoot 'tasks\ultravnc-launcher.xml'
$ultraVncTaskName = 'KnowledgeGraph UltraVNC Launcher'
$portalPasswordPath = Join-Path $secretsRoot 'portal-password.txt'
$portalCredentialsPath = Join-Path $secretsRoot 'portal-credentials.txt'
$userMappingPath = Join-Path $secretsRoot 'user-mapping.xml'
$dockerDesktopPath = 'C:\Program Files\Docker\Docker\Docker Desktop.exe'
$rdpRegistryPath = 'HKLM:\System\CurrentControlSet\Control\Terminal Server'
$rdpTcpPath = 'HKLM:\System\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp'
$localPortalUrl = "https://localhost:$GuacamolePort/"
$caddyRootCertPath = Join-Path $stackRoot 'caddy-data\caddy\pki\authorities\local\root.crt'
$isAdministrator = Test-Administrator

if (-not $isAdministrator) {
    try {
        & $ultraVncPersistenceScript -LaunchNow
    }
    catch {
        throw 'Non-elevated install mode can only run from the real logged-in desktop session. The current session could not register Startup-folder persistence.'
    }
    Write-Host 'Configured user-session UltraVNC persistence without elevation.'
    Write-Host "Existing portal should remain reachable at $localPortalUrl"
    return
}

New-Item -ItemType Directory -Force -Path $guacamoleRoot, $secretsRoot | Out-Null

if (-not (Test-Path -LiteralPath $portalPasswordPath)) {
    Set-Content -LiteralPath $portalPasswordPath -Value (New-RandomPassword) -Encoding UTF8
}

$portalPassword = (Get-Content -LiteralPath $portalPasswordPath -Raw).Trim()
$escapedPortalUsername = [System.Security.SecurityElement]::Escape($PortalUsername)
$escapedPortalPassword = [System.Security.SecurityElement]::Escape($portalPassword)
$escapedConnectionName = [System.Security.SecurityElement]::Escape("$env:COMPUTERNAME Desktop")

$userMapping = @"
<user-mapping>
    <authorize username="$escapedPortalUsername" password="$escapedPortalPassword">
        <connection name="$escapedConnectionName">
            <protocol>vnc</protocol>
            <param name="hostname">host.docker.internal</param>
            <param name="port">5900</param>
            <param name="color-depth">32</param>
            <param name="cursor">remote</param>
            <param name="read-only">false</param>
        </connection>
    </authorize>
</user-mapping>
"@

Set-Content -LiteralPath $userMappingPath -Value $userMapping -Encoding UTF8

$credentialNote = @"
Portal URL: $localPortalUrl
Portal username: $PortalUsername
Portal password: $portalPassword

The shared desktop opens directly after the portal login.
No separate Windows password prompt is expected in the browser session.
"@

Set-Content -LiteralPath $portalCredentialsPath -Value $credentialNote.Trim() -Encoding UTF8

Set-ItemProperty -Path $rdpRegistryPath -Name fDenyTSConnections -Value 0
Set-ItemProperty -Path $rdpTcpPath -Name UserAuthentication -Value 1
Enable-NetFirewallRule -DisplayGroup 'Remote Desktop' | Out-Null
Set-Service -Name TermService -StartupType Manual
Start-Service -Name TermService

$activeUser = (Get-CimInstance -ClassName Win32_ComputerSystem).UserName
if ($activeUser) {
    $rdpMembers = @(Get-LocalGroupMember -Group 'Remote Desktop Users' -ErrorAction SilentlyContinue | ForEach-Object Name)
    if ($rdpMembers -notcontains $activeUser) {
        Add-LocalGroupMember -Group 'Remote Desktop Users' -Member $activeUser
    }
}

if ($DisableSleepOnAc) {
    powercfg /change standby-timeout-ac 0 | Out-Null
    powercfg /change hibernate-timeout-ac 0 | Out-Null
}

if (-not (Test-Path -LiteralPath $ultraVncRoot)) {
    throw "UltraVNC portable files are missing at $ultraVncRoot."
}

Set-Service -Name 'com.docker.service' -StartupType Automatic
if ((Get-Service -Name 'com.docker.service').Status -ne 'Running') {
    Start-Service -Name 'com.docker.service'
}

Wait-ForDocker -DockerDesktopPath $dockerDesktopPath

Push-Location $stackRoot
try {
    & docker compose pull
    & docker compose up -d
}
finally {
    Pop-Location
}

Register-UltraVncLauncherTask -TaskName $ultraVncTaskName -TaskXmlPath $ultraVncTaskXmlPath
& $ultraVncPersistenceScript

$caddyCertReady = $false
for ($attempt = 1; $attempt -le 30; $attempt++) {
    if (Test-Path -LiteralPath $caddyRootCertPath) {
        $caddyCertReady = $true
        break
    }
    Start-Sleep -Seconds 2
}

if (-not $caddyCertReady) {
    throw "Caddy root certificate was not generated at $caddyRootCertPath."
}

Import-Certificate -FilePath $caddyRootCertPath -CertStoreLocation 'Cert:\LocalMachine\Root' | Out-Null

$portalReady = $false
for ($attempt = 1; $attempt -le 30; $attempt++) {
    try {
        $response = Invoke-WebRequest -Uri $localPortalUrl -UseBasicParsing -TimeoutSec 5
        if ($response.StatusCode -in 200, 302) {
            $portalReady = $true
            break
        }
    }
    catch {
        Start-Sleep -Seconds 2
    }
}

if (-not $portalReady) {
    throw "Guacamole did not become reachable at $localPortalUrl."
}

Write-Host "Local browser portal is ready at $localPortalUrl"
Write-Host "Credentials saved to $portalCredentialsPath"
