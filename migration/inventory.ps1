param(
    [string]$Root = (Split-Path -Parent $PSScriptRoot),
    [string]$Out = (Join-Path $PSScriptRoot 'MIGRATION-INVENTORY.json'),
    [switch]$WithHashes
)

$ErrorActionPreference = 'Stop'

$resolvedRoot = (Resolve-Path -LiteralPath $Root).Path
$files = Get-ChildItem -LiteralPath $resolvedRoot -Recurse -File -Force -ErrorAction SilentlyContinue

$items = foreach ($file in $files) {
    $relative = $file.FullName.Substring($resolvedRoot.Length).TrimStart('\')
    $row = [ordered]@{
        path = $relative.Replace('\', '/')
        bytes = $file.Length
        last_write_time = $file.LastWriteTimeUtc.ToString('o')
    }
    if ($WithHashes) {
        $row.sha256 = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
    }
    [PSCustomObject]$row
}

$summary = [ordered]@{
    root = $resolvedRoot
    generated_at = (Get-Date).ToUniversalTime().ToString('o')
    file_count = @($items).Count
    total_bytes = (@($items) | Measure-Object -Property bytes -Sum).Sum
    with_hashes = [bool]$WithHashes
    important_paths = [ordered]@{
        planning = '.planning'
        pii_redactor = 'tools/pii-redactor'
        pii_docs = 'tools/pii-redactor/docs'
        pii_fixtures = 'tools/pii-redactor/scale-tests/fixtures'
        pii_external = 'tools/pii-redactor/scale-tests/external'
        pii_runs = 'tools/pii-redactor/scale-tests/runs'
        manifests = 'manifests'
        raw = 'raw'
        scripts = 'scripts'
        slack_agent_team_db = 'tools/slack-agent-team/data/agent_team.db'
    }
    files = @($items)
}

$outParent = Split-Path -Parent $Out
if ($outParent) {
    New-Item -ItemType Directory -Force -Path $outParent | Out-Null
}

$summary | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $Out -Encoding UTF8

Write-Output "Inventory written: $Out"
Write-Output "Files: $($summary.file_count)"
Write-Output "Bytes: $($summary.total_bytes)"
