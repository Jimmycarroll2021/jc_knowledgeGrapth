param(
    [Parameter(Mandatory = $true)]
    [string[]]$SourceId
)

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

function Get-CandidateNotes {
    param($Row)

    if ($Row.notes_touched) {
        return $Row.notes_touched -split ';' | ForEach-Object { $_.Trim() } | Where-Object { $_ }
    }

    $titleWords = ($Row.title -split '[^A-Za-z0-9]+' | Where-Object { $_.Length -ge 4 })
    $matches = New-Object System.Collections.Generic.HashSet[string]
    foreach ($file in $compiledFiles) {
        $content = Get-Content -LiteralPath $file.FullName -Raw
        foreach ($word in $titleWords) {
            if ($file.BaseName -match [regex]::Escape($word) -or $content -match [regex]::Escape($word)) {
                $rel = (Get-RelativePathCompat -BasePath $repoRoot -TargetPath $file.FullName).Replace('\', '/')
                $null = $matches.Add($rel)
                break
            }
        }
    }
    return $matches.ToArray() | Sort-Object
}

$rows = Import-Csv -LiteralPath $manifestPath
$selected = $rows | Where-Object { $SourceId -contains $_.source_id }

if (-not $selected) {
    throw "No matching source IDs found."
}

foreach ($row in $selected) {
    Write-Output "[$($row.source_id)] $($row.title)"
    Write-Output "Path: $($row.path)"
    Write-Output "Suggested notes to review:"
    $candidates = Get-CandidateNotes -Row $row
    if (-not $candidates -or $candidates.Count -eq 0) {
        Write-Output "- No candidates found. Review manually."
    } else {
        foreach ($candidate in $candidates) {
            Write-Output "- $candidate"
        }
    }
    Write-Output ""
}
