param(
    [string]$BaseUrl
)

$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$envExample = Join-Path $projectRoot ".env.example"
$envFile = Join-Path $projectRoot ".env"
$dataRoot = Join-Path $projectRoot "data"
$docsRoot = Join-Path $dataRoot "docs"
$testRunsRoot = Join-Path $dataRoot "test-runs"

if (-not (Test-Path $envFile)) {
    Copy-Item -Path $envExample -Destination $envFile
    Write-Host "Created $envFile from .env.example"
} else {
    Write-Host ".env already exists"
}

New-Item -ItemType Directory -Force -Path $dataRoot | Out-Null
New-Item -ItemType Directory -Force -Path $docsRoot | Out-Null
New-Item -ItemType Directory -Force -Path $testRunsRoot | Out-Null

if ($BaseUrl) {
    & (Join-Path $PSScriptRoot "render-slack-manifest.ps1") -BaseUrl $BaseUrl
}

Write-Host ""
Write-Host "Bootstrap complete."
Write-Host "Next steps:"
Write-Host "  1. Fill in .env"
Write-Host "  2. Run .\\scripts\\start-dev.ps1"
if (-not $BaseUrl) {
    Write-Host "  3. Render the Slack manifest when you know the public URL:"
    Write-Host "     .\\scripts\\render-slack-manifest.ps1 -BaseUrl https://your-hostname"
}
