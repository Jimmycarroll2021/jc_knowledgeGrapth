param(
    [switch]$All,
    [int]$Limit = 0,
    [switch]$NoNotion,
    [switch]$NoGitHub
)

$ErrorActionPreference = "Stop"

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$script = @'
from __future__ import annotations

import json
import sys
from pathlib import Path

from slack_agent_team.propertypeek import dumps, sync_propertypeek_backlog
from slack_agent_team.settings import Settings

project_root = Path(sys.argv[1])
include_done = sys.argv[2].lower() == "true"
limit = int(sys.argv[3])
notion = sys.argv[4].lower() == "true"
github = sys.argv[5].lower() == "true"

settings = Settings.from_env(project_root)
summary = sync_propertypeek_backlog(
    settings,
    include_done=include_done,
    limit=limit or None,
    notion=notion,
    github=github,
)

print(dumps(summary))
'@

Push-Location $ProjectRoot
try {
    $env:PYTHONPATH = (Join-Path $ProjectRoot "src")
    $script | python - $ProjectRoot $All.IsPresent $Limit (-not $NoNotion.IsPresent) (-not $NoGitHub.IsPresent)
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
finally {
    Pop-Location
}
