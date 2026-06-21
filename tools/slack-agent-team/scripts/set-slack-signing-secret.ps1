$ErrorActionPreference = 'Stop'

$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$envPath = Join-Path $projectRoot ".env"

if (-not (Test-Path -LiteralPath $envPath)) {
    throw ".env was not found at $envPath. Run scripts\bootstrap.ps1 first."
}

$secureSecret = Read-Host -Prompt "Slack signing secret" -AsSecureString
$secretPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureSecret)
try {
    $secret = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($secretPointer)
}
finally {
    if ($secretPointer -ne [IntPtr]::Zero) {
        [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($secretPointer)
    }
}

if ([string]::IsNullOrWhiteSpace($secret)) {
    throw "Slack signing secret cannot be empty."
}

$lines = Get-Content -Path $envPath
$updated = $false
$nextLines = foreach ($line in $lines) {
    if ($line -like "SLACK_SIGNING_SECRET=*") {
        $updated = $true
        "SLACK_SIGNING_SECRET=$secret"
    }
    else {
        $line
    }
}

if (-not $updated) {
    $nextLines += "SLACK_SIGNING_SECRET=$secret"
}

Set-Content -Path $envPath -Value $nextLines -Encoding UTF8
Write-Host "Updated SLACK_SIGNING_SECRET in $envPath"
