param(
    [string]$ShareName = 'KnowledgeGraphMig',
    [string]$InterfaceAlias = 'Ethernet 3',
    [switch]$ReadWrite
)

$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
$accessMode = if ($ReadWrite) { 'Full' } else { 'Read' }

Write-Output "Opening Ethernet migration share..."
Write-Output "Project:   $repoRoot"
Write-Output "Share:     $ShareName"
Write-Output "Access:    $accessMode"
Write-Output "Interface: $InterfaceAlias"

try {
    Set-NetConnectionProfile -InterfaceAlias $InterfaceAlias -NetworkCategory Private
} catch {
    Write-Warning "Could not set network profile to Private for ${InterfaceAlias}: $($_.Exception.Message)"
}

Enable-NetFirewallRule -DisplayGroup 'File and Printer Sharing' | Out-Null

$existing = Get-SmbShare -Name $ShareName -ErrorAction SilentlyContinue
if ($existing) {
    Remove-SmbShare -Name $ShareName -Force
}

if ($ReadWrite) {
    New-SmbShare -Name $ShareName -Path $repoRoot -FullAccess 'Everyone' | Out-Null
} else {
    New-SmbShare -Name $ShareName -Path $repoRoot -ReadAccess 'Everyone' | Out-Null
}

$ips = Get-NetIPAddress -InterfaceAlias $InterfaceAlias -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty IPAddress

Write-Output ""
Write-Output "Share is open."
foreach ($ip in $ips) {
    Write-Output "\\$ip\$ShareName"
}
Write-Output ""
Write-Output "On the GPU machine, run:"
foreach ($ip in $ips) {
    Write-Output ".\migration\ethernet-target-pull.ps1 -SourceIp $ip -DestinationRoot C:\KnowledgeGraph"
}
Write-Output ""
Write-Output "When finished, close the share with:"
Write-Output ".\migration\ethernet-close-share.ps1"
