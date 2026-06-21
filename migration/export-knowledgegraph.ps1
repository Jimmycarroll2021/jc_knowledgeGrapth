param(
    [Parameter(Mandatory = $true)]
    [string]$DestinationRoot,
    [ValidateSet('Full', 'Clean')]
    [string]$Mode = 'Full'
)

$ErrorActionPreference = 'Stop'

$sourceRoot = Split-Path -Parent $PSScriptRoot
$destinationRootResolved = [System.IO.Path]::GetFullPath($DestinationRoot)
$destinationProject = Join-Path $destinationRootResolved 'KnowledgeGraph'

New-Item -ItemType Directory -Force -Path $destinationRootResolved | Out-Null

Write-Output "Source:      $sourceRoot"
Write-Output "Destination: $destinationProject"
Write-Output "Mode:        $Mode"

$robocopyArgs = @(
    $sourceRoot,
    $destinationProject,
    '/E',
    '/COPY:DAT',
    '/DCOPY:DAT',
    '/R:2',
    '/W:2',
    '/XJ',
    '/TEE',
    '/NP',
    "/LOG:$(Join-Path $destinationRootResolved 'robocopy-export.log')"
)

if ($Mode -eq 'Clean') {
    $robocopyArgs += @(
        '/XD',
        '__pycache__',
        '.pytest_cache',
        '.mypy_cache',
        '.ruff_cache',
        'node_modules',
        '.venv',
        'venv',
        '/XF',
        '*.pyc',
        '*.pyo'
    )
}

& robocopy @robocopyArgs
$exitCode = $LASTEXITCODE

if ($exitCode -ge 8) {
    throw "Robocopy failed with exit code $exitCode. See $(Join-Path $destinationRootResolved 'robocopy-export.log')"
}

Write-Output "Robocopy completed with exit code $exitCode."
Write-Output "Export root: $destinationRootResolved"
Write-Output "Project copy: $destinationProject"
Write-Output "Next: run migration\inventory.ps1 against the copied project."
