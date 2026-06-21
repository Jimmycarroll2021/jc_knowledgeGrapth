$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
$manifestPath = Join-Path $repoRoot 'manifests\sources.csv'
$compiledRoots = @('concepts', 'algorithms', 'people', 'paper-notes', 'books', 'knowledgeforge')

function Get-RelativePathCompat {
    param(
        [string]$BasePath,
        [string]$TargetPath
    )
    $baseUri = [uri](([System.IO.Path]::GetFullPath($BasePath)).TrimEnd('\') + '\')
    $targetUri = [uri]([System.IO.Path]::GetFullPath($TargetPath))
    return [uri]::UnescapeDataString($baseUri.MakeRelativeUri($targetUri).ToString()).Replace('/', '\')
}

$compiledFiles = foreach ($root in $compiledRoots) {
    Get-ChildItem -LiteralPath (Join-Path $repoRoot $root) -Filter *.md -File
}
$compiledFiles += Get-Item -LiteralPath (Join-Path $repoRoot '00 - MOC.md')
$compiledFiles += Get-Item -LiteralPath (Join-Path $repoRoot '01 - Operations.md')

function Get-FrontmatterObject {
    param([string]$Path)
    $text = Get-Content -LiteralPath $Path -Raw
    if ($text -notmatch '(?s)^---\r?\n(.*?)\r?\n---') {
        return $null
    }
    $yaml = $matches[1] -split "`r?`n"
    $data = [ordered]@{}
    $currentKey = $null
    foreach ($line in $yaml) {
        if ($line -match '^([A-Za-z_]+):\s*(.*)$') {
            $currentKey = $matches[1]
            $value = $matches[2].Trim()
            if ($value -eq '') {
                $data[$currentKey] = @()
            } elseif ($value -eq '[]') {
                $data[$currentKey] = @()
            } else {
                $data[$currentKey] = $value
            }
            continue
        }
        if ($line -match '^\s*-\s*(.+)$' -and $currentKey) {
            if ($data[$currentKey] -isnot [System.Collections.IList]) {
                $data[$currentKey] = @($data[$currentKey])
            }
            $data[$currentKey] += $matches[1].Trim()
        }
    }
    return [PSCustomObject]$data
}

$manifest = Import-Csv -LiteralPath $manifestPath | Group-Object source_id -AsHashTable -AsString
$stale = @()

foreach ($file in $compiledFiles) {
    $frontmatter = Get-FrontmatterObject -Path $file.FullName
    if (-not $frontmatter -or -not $frontmatter.source_ids -or -not $frontmatter.last_compiled) {
        continue
    }
    $lastCompiled = [datetime]::Parse($frontmatter.last_compiled)
    $sourceDates = @()
    foreach ($sourceId in $frontmatter.source_ids) {
        if ($manifest.ContainsKey($sourceId)) {
            $sourceDates += [datetime]::Parse($manifest[$sourceId].added_on)
        }
    }
    if ($sourceDates.Count -eq 0) {
        continue
    }
    $latestSource = ($sourceDates | Sort-Object -Descending | Select-Object -First 1)
    if ($latestSource -gt $lastCompiled) {
        $stale += [PSCustomObject]@{
            Note         = (Get-RelativePathCompat -BasePath $repoRoot -TargetPath $file.FullName).Replace('\', '/')
            LastCompiled = $lastCompiled.ToString('yyyy-MM-dd')
            LatestSource = $latestSource.ToString('yyyy-MM-dd')
        }
    }
}

if ($stale.Count -eq 0) {
    Write-Output 'No stale compiled notes found.'
    exit 0
}

$stale | Format-Table -AutoSize
exit 1
