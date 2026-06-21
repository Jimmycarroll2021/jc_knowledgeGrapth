param(
    [Parameter(Mandatory = $true)]
    [string]$Path,
    [string]$Title,
    [ValidateSet('paper', 'book', 'article', 'note', 'dataset', 'image', 'other')]
    [string]$SourceType = 'article',
    [string]$CanonicalUrl,
    [switch]$AllowRaw
)

$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
$manifestPath = Join-Path $repoRoot 'manifests\sources.csv'

function Get-RelativePathCompat {
    param(
        [string]$BasePath,
        [string]$TargetPath
    )
    $baseUri = [uri](([System.IO.Path]::GetFullPath($BasePath)).TrimEnd('\') + '\')
    $targetUri = [uri]([System.IO.Path]::GetFullPath($TargetPath))
    return [uri]::UnescapeDataString($baseUri.MakeRelativeUri($targetUri).ToString()).Replace('/', '\')
}

$resolved = Resolve-Path -LiteralPath $Path
$relativePath = (Get-RelativePathCompat -BasePath $repoRoot -TargetPath $resolved.Path).Replace('\', '/')

if (-not $AllowRaw -and $relativePath -notlike 'raw/redacted/*') {
    throw (
        "Direct source registration is restricted to raw/redacted paths. " +
        "Use scripts/register-source-secure.ps1 for KG/RAG ingestion, or pass -AllowRaw for explicitly reviewed non-PII sources."
    )
}

if (-not (Test-Path -LiteralPath $manifestPath)) {
    throw "Manifest not found: $manifestPath"
}

$rows = Import-Csv -LiteralPath $manifestPath
$nextNumber = 1
if ($rows.Count -gt 0) {
    $numbers = @(
        $rows.source_id |
            Where-Object { $_ -match '^SRC-\d+$' } |
            ForEach-Object { [int]($_ -replace '^SRC-', '') }
    )
    if ($numbers.Count -gt 0) {
        $nextNumber = [int](($numbers | Measure-Object -Maximum).Maximum) + 1
    }
}

$sourceId = 'SRC-{0:D3}' -f ([int]$nextNumber)
if (-not $Title) {
    $Title = [System.IO.Path]::GetFileNameWithoutExtension($resolved.Path)
}

$newRow = [PSCustomObject]@{
    source_id      = $sourceId
    title          = $Title
    source_type    = $SourceType
    path           = $relativePath
    added_on       = (Get-Date).ToString('yyyy-MM-dd')
    status         = 'registered'
    canonical_url  = $CanonicalUrl
    notes_touched  = ''
}

($rows + $newRow) |
    Export-Csv -LiteralPath $manifestPath -NoTypeInformation

Write-Output "Registered $sourceId -> $relativePath"
