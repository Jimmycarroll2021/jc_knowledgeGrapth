param(
    [Parameter(Mandatory = $true)]
    [string]$Path,
    [string]$Title,
    [ValidateSet('paper', 'book', 'article', 'note', 'dataset', 'image', 'other')]
    [string]$SourceType = 'article',
    [string]$CanonicalUrl,
    [string]$Policy = 'kg_rag_default'
)

$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
$piiTool = Join-Path $repoRoot 'tools\pii-redactor'
$safeRoot = Join-Path $repoRoot 'raw\redacted'
$manifestDir = Join-Path $repoRoot 'manifests\pii-redaction'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$manifestPath = Join-Path $manifestDir "$stamp.jsonl"
$resolvedInput = (Resolve-Path -LiteralPath $Path).Path

if (-not (Test-Path -LiteralPath $piiTool)) {
    throw "PII tool not found: $piiTool"
}

New-Item -ItemType Directory -Force -Path $safeRoot | Out-Null
New-Item -ItemType Directory -Force -Path $manifestDir | Out-Null

Push-Location $piiTool
try {
    $env:PIIR_POLICY_PROFILE = $Policy
    python -m pii_redactor.cli --policy $Policy ingest `
        --input $resolvedInput `
        --output $safeRoot `
        --manifest $manifestPath `
        --source-prefix 'KGSAFE' `
        --fail-fast
} finally {
    Pop-Location
}

if ($LASTEXITCODE -ne 0) {
    throw "PII gated ingest failed for $Path"
}

if (-not (Test-Path -LiteralPath $manifestPath) -or (Get-Item -LiteralPath $manifestPath).Length -eq 0) {
    throw "PII gated ingest produced an empty manifest for $Path"
}

$firstRow = Get-Content -LiteralPath $manifestPath -First 1 | ConvertFrom-Json
if (-not $firstRow.output_path) {
    throw "PII gated ingest did not produce an output path."
}

& (Join-Path $PSScriptRoot 'register-source.ps1') `
    -Path $firstRow.output_path `
    -Title $Title `
    -SourceType $SourceType `
    -CanonicalUrl $CanonicalUrl

Write-Output "PII manifest: $manifestPath"
