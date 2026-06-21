$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $projectRoot

if (-not (Test-Path ".env")) {
    Write-Host ".env missing. Running bootstrap first."
    & (Join-Path $PSScriptRoot "bootstrap.ps1")
}

python .\run_dev_server.py
