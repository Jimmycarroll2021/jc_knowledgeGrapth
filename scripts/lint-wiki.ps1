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
$allMarkdownFiles = Get-ChildItem -LiteralPath $repoRoot -Filter *.md -File -Recurse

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
            if ($value -eq '' -or $value -eq '[]') {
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

function Get-WikiLinks {
    param([string]$Text)
    [regex]::Matches($Text, '\[\[([^\]|#]+)') | ForEach-Object { $_.Groups[1].Value.Trim() }
}

function Get-PrimaryHeading {
    param([string]$Text)
    $match = [regex]::Match($Text, '(?m)^#\s+(.+)$')
    if ($match.Success) {
        return $match.Groups[1].Value.Trim()
    }
    return $null
}

$manifest = Import-Csv -LiteralPath $manifestPath
$manifestIds = @($manifest.source_id)
$titleMap = @{}
$aliasMap = @{}

foreach ($file in $allMarkdownFiles) {
    $titleMap[$file.BaseName] = $true
    $text = Get-Content -LiteralPath $file.FullName -Raw
    $heading = Get-PrimaryHeading -Text $text
    if ($heading) {
        $titleMap[$heading] = $true
    }
    $frontmatter = Get-FrontmatterObject -Path $file.FullName
    if ($frontmatter -and $frontmatter.aliases) {
        foreach ($alias in $frontmatter.aliases) {
            $aliasMap[$alias] = $true
        }
    }
}

$errors = New-Object System.Collections.Generic.List[string]
$requiredFields = @('type', 'status', 'source_ids', 'last_compiled', 'last_reviewed', 'aliases', 'tags')

foreach ($file in $compiledFiles) {
    $relative = (Get-RelativePathCompat -BasePath $repoRoot -TargetPath $file.FullName).Replace('\', '/')
    $text = Get-Content -LiteralPath $file.FullName -Raw
    $frontmatter = Get-FrontmatterObject -Path $file.FullName
    if (-not $frontmatter) {
        $errors.Add("${relative}: missing frontmatter")
        continue
    }

    foreach ($field in $requiredFields) {
        if (-not ($frontmatter.PSObject.Properties.Name -contains $field)) {
            $errors.Add("${relative}: missing '$field'")
        }
    }

    if ($frontmatter.type -notin @('moc', 'system')) {
        if (-not $frontmatter.source_ids -or $frontmatter.source_ids.Count -eq 0) {
            $errors.Add("${relative}: missing source_ids")
        } else {
            foreach ($sourceId in $frontmatter.source_ids) {
                if ($manifestIds -notcontains $sourceId) {
                    $errors.Add("${relative}: unknown source_id '$sourceId'")
                }
            }
        }
    }

    foreach ($link in (Get-WikiLinks -Text $text | Sort-Object -Unique)) {
        if (-not $titleMap.ContainsKey($link) -and -not $aliasMap.ContainsKey($link)) {
            $errors.Add("${relative}: broken wikilink '$link'")
        }
    }
}

foreach ($row in $manifest) {
    $sourcePath = Join-Path $repoRoot $row.path
    if (-not (Test-Path -LiteralPath $sourcePath)) {
        $errors.Add("manifests/sources.csv: missing source path '$($row.path)'")
    }
}

if ($errors.Count -eq 0) {
    Write-Output 'Lint passed.'
    exit 0
}

$errors | ForEach-Object { Write-Output $_ }
exit 1
