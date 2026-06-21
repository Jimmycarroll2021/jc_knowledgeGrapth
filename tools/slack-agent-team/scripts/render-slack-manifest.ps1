param(
    [Parameter(Mandatory = $true)]
    [string]$BaseUrl,

    [string]$TemplatePath,

    [string]$OutputPath
)

if (-not $TemplatePath) {
    $TemplatePath = Join-Path $PSScriptRoot "..\slack-app-manifest.template.yaml"
}
if (-not $OutputPath) {
    $OutputPath = Join-Path $PSScriptRoot "..\slack-app-manifest.rendered.yaml"
}

$resolvedTemplate = (Resolve-Path $TemplatePath).Path
$resolvedOutput = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPath)
$normalizedBaseUrl = $BaseUrl.TrimEnd("/")

$content = Get-Content -Path $resolvedTemplate -Raw
$rendered = $content.Replace("__PUBLIC_BASE_URL__", $normalizedBaseUrl)

Set-Content -Path $resolvedOutput -Value $rendered -Encoding UTF8

Write-Host "Rendered Slack manifest:"
Write-Host "  $resolvedOutput"
