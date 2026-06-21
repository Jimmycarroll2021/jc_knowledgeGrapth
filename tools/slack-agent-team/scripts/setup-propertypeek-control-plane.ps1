param(
    [string]$Owner = "Jimmycarroll2021",
    [string]$RepoName = "propertypeek2.0",
    [string]$FallbackRepoName = "propertypeek-2",
    [switch]$RebuildContainer
)

$ErrorActionPreference = "Stop"

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$EnvPath = Join-Path $ProjectRoot ".env"
$PropertyPeekRoot = "C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0"
$BacklogPath = Join-Path $PropertyPeekRoot "Master Plan\Agile\02 Backlog\backlog.yaml"
$RosterPath = Join-Path $PropertyPeekRoot "Master Plan\Agile\AGENT-ROSTER.md"
$BoardPath = Join-Path $PropertyPeekRoot "Master Plan\Agile\03 Board\Board.md"

function Read-EnvFile {
    param([string]$Path)
    $values = @{}
    if (-not (Test-Path -LiteralPath $Path)) {
        return $values
    }
    Get-Content -LiteralPath $Path -Encoding UTF8 | ForEach-Object {
        if ($_ -match '^\s*#' -or $_ -notmatch '=') {
            return
        }
        $key, $value = $_ -split '=', 2
        $values[$key.Trim()] = $value.Trim()
    }
    return $values
}

function Update-EnvFile {
    param(
        [string]$Path,
        [hashtable]$Updates
    )
    $lines = @()
    if (Test-Path -LiteralPath $Path) {
        $lines = @(Get-Content -LiteralPath $Path -Encoding UTF8)
    }
    $present = @{}
    $newLines = foreach ($line in $lines) {
        if ($line -match '^\s*#' -or $line -notmatch '=') {
            $line
            continue
        }
        $key, $value = $line -split '=', 2
        $name = $key.Trim()
        if ($Updates.ContainsKey($name)) {
            $present[$name] = $true
            "$name=$($Updates[$name])"
        }
        else {
            $line
        }
    }
    foreach ($key in $Updates.Keys) {
        if (-not $present.ContainsKey($key)) {
            $newLines += "$key=$($Updates[$key])"
        }
    }
    Set-Content -LiteralPath $Path -Value $newLines -Encoding UTF8
}

function Get-GitHubHeaders {
    param([string]$Token)
    $headers = @{
        "Accept" = "application/vnd.github+json"
        "X-GitHub-Api-Version" = "2022-11-28"
        "User-Agent" = "slack-agent-team-propertypeek-setup"
    }
    if ($Token) {
        $headers["Authorization"] = "Bearer $Token"
    }
    return $headers
}

function Test-RepoApi {
    param(
        [string]$RepoFull,
        [hashtable]$Headers
    )
    try {
        $repo = Invoke-RestMethod -Method GET -Uri "https://api.github.com/repos/$RepoFull" -Headers $Headers -TimeoutSec 30 -ErrorAction Stop
        return @{ exists = $true; url = $repo.html_url; sshUrl = $repo.ssh_url }
    }
    catch {
        $response = $_.Exception.Response
        $status = if ($response) { [int]$response.StatusCode } else { 0 }
        return @{ exists = $false; status = $status; url = "https://github.com/$RepoFull"; sshUrl = "git@github.com:$RepoFull.git" }
    }
}

function New-GitHubRepo {
    param(
        [string]$Name,
        [hashtable]$Headers
    )
    $body = @{
        name = $Name
        private = $true
        description = "PropertyPeek 2.0 delivery and agent-control-plane issues"
        auto_init = $true
    } | ConvertTo-Json
    return Invoke-RestMethod -Method POST -Uri "https://api.github.com/user/repos" -Headers $Headers -ContentType "application/json" -Body $body -TimeoutSec 30 -ErrorAction Stop
}

function Test-RepoSsh {
    param([string]$SshRepo)
    $candidate = Join-Path $ProjectRoot "..\..\system\generated-secrets\github-ssh\id_ed25519_github_machine"
    $resolved = $null
    if (Test-Path -LiteralPath $candidate) {
        $resolved = (Resolve-Path -LiteralPath $candidate).Path
        $env:GIT_SSH_COMMAND = "ssh -i `"$resolved`" -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
    }
    cmd /c "git ls-remote $SshRepo HEAD >NUL 2>NUL"
    $code = $LASTEXITCODE
    return @{ ok = ($code -eq 0); key = $resolved }
}

if (-not (Test-Path -LiteralPath $BacklogPath)) {
    throw "PropertyPeek backlog not found: $BacklogPath"
}

$values = Read-EnvFile -Path $EnvPath
$repoFull = "$Owner/$RepoName"
$headers = Get-GitHubHeaders -Token $values["GITHUB_TOKEN"]
$apiStatus = Test-RepoApi -RepoFull $repoFull -Headers $headers
$repoStatus = "missing"
$repoUrl = $apiStatus.url

if ($apiStatus.exists) {
    $repoStatus = "exists"
}
elseif ($values["GITHUB_TOKEN"]) {
    try {
        $created = New-GitHubRepo -Name $RepoName -Headers $headers
        $repoStatus = "created"
        $repoUrl = $created.html_url
    }
    catch {
        $repoFull = "$Owner/$FallbackRepoName"
        $fallbackStatus = Test-RepoApi -RepoFull $repoFull -Headers $headers
        if ($fallbackStatus.exists) {
            $repoStatus = "exists-fallback"
            $repoUrl = $fallbackStatus.url
        }
        else {
            $created = New-GitHubRepo -Name $FallbackRepoName -Headers $headers
            $repoStatus = "created-fallback"
            $repoUrl = $created.html_url
        }
    }
}
else {
    $repoStatus = "blocked-no-github-api-token"
}

$updates = @{
    "GITHUB_REPO" = $repoFull
    "GITHUB_SSH_REPO" = "git@github.com:$repoFull.git"
    "GITHUB_ISSUE_BRIDGE_ENABLED" = "false"
    "GITHUB_DEFAULT_BASE_BRANCH" = "main"
    "PP_PROJECT_ROOT" = $PropertyPeekRoot
    "PP_BACKLOG_PATH" = $BacklogPath
    "PP_AGENT_ROSTER_PATH" = $RosterPath
    "PP_BOARD_PATH" = $BoardPath
}
Update-EnvFile -Path $EnvPath -Updates $updates

$ssh = Test-RepoSsh -SshRepo $updates["GITHUB_SSH_REPO"]

if ($RebuildContainer) {
    Push-Location $ProjectRoot
    try {
        docker compose up -d --build
    }
    finally {
        Pop-Location
    }
}

[pscustomobject]@{
    propertypeek_root = $PropertyPeekRoot
    backlog = $BacklogPath
    github_repository = $repoFull
    github_status = $repoStatus
    github_url = $repoUrl
    ssh_repo_reachable = $ssh.ok
    env_updated = $true
    container_rebuilt = [bool]$RebuildContainer
} | ConvertTo-Json
