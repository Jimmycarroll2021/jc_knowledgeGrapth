param(
    [string]$SourceIp = '192.168.100.2',
    [string]$ShareName = 'KnowledgeGraphMig',
    [string]$DestinationRoot = 'C:\KnowledgeGraph',
    [switch]$Mirror
)

$ErrorActionPreference = 'Stop'

$source = "\\$SourceIp\$ShareName"
$destination = [System.IO.Path]::GetFullPath($DestinationRoot)
$log = Join-Path $destination 'migration-ethernet-robocopy.log'

Write-Output "Ethernet pull transfer"
Write-Output "Source:      $source"
Write-Output "Destination: $destination"

New-Item -ItemType Directory -Force -Path $destination | Out-Null

$args = @(
    $source,
    $destination,
    '/E',
    '/COPY:DAT',
    '/DCOPY:DAT',
    '/R:2',
    '/W:2',
    '/MT:16',
    '/Z',
    '/XJ',
    '/TEE',
    '/NP',
    "/LOG:$log"
)

if ($Mirror) {
    $args += '/MIR'
}

& robocopy @args
$exitCode = $LASTEXITCODE

if ($exitCode -ge 8) {
    throw "Robocopy failed with exit code $exitCode. See $log"
}

Write-Output "Transfer completed with robocopy exit code $exitCode."
Write-Output "Log: $log"
Write-Output ""
Write-Output "Next:"
Write-Output "Set-Location $destination"
Write-Output ".\migration\restore-on-gpu-machine.ps1 -PullModel"
