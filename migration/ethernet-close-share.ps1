param(
    [string]$ShareName = 'KnowledgeGraphMig',
    [string]$TransferUser = 'KGTransfer',
    [switch]$RemoveTransferUser
)

$ErrorActionPreference = 'Stop'

$existing = Get-SmbShare -Name $ShareName -ErrorAction SilentlyContinue
if ($existing) {
    Remove-SmbShare -Name $ShareName -Force
    Write-Output "Removed SMB share: $ShareName"
} else {
    Write-Output "SMB share not found: $ShareName"
}

Write-Output "File and Printer Sharing firewall rules remain enabled. Disable manually if required."

if ($RemoveTransferUser) {
    $repoRoot = Split-Path -Parent $PSScriptRoot
    icacls $repoRoot /remove:g $TransferUser /T /C | Out-Null
    $existingUser = Get-LocalUser -Name $TransferUser -ErrorAction SilentlyContinue
    if ($existingUser) {
        Remove-LocalUser -Name $TransferUser
        Write-Output "Removed local transfer user: $TransferUser"
    } else {
        Write-Output "Transfer user not found: $TransferUser"
    }
}
