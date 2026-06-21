param(
    [string]$BaseUrl = "http://127.0.0.1:8088",
    [int]$GitHubWaitSeconds = 120,
    [switch]$SkipGitHubWait
)

$ErrorActionPreference = 'Stop'

$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$script = @'
from __future__ import annotations

import hashlib
import hmac
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

root = Path.cwd()
base_url = sys.argv[1].rstrip("/")
github_wait_seconds = int(sys.argv[2])
skip_github_wait = sys.argv[3].lower() == "true"

values = {}
for raw in (root / ".env").read_text(encoding="utf-8-sig").splitlines():
    if "=" in raw and not raw.strip().startswith("#"):
        key, value = raw.split("=", 1)
        values[key.strip()] = value.strip()

secret = values.get("SLACK_SIGNING_SECRET")
if not secret:
    raise SystemExit("SLACK_SIGNING_SECRET is missing from .env")


def signed_headers(body: bytes, content_type: str) -> dict[str, str]:
    timestamp = str(int(time.time()))
    signature = "v0=" + hmac.new(
        secret.encode("utf-8"),
        f"v0:{timestamp}:".encode("utf-8") + body,
        hashlib.sha256,
    ).hexdigest()
    return {
        "Content-Type": content_type,
        "X-Slack-Request-Timestamp": timestamp,
        "X-Slack-Signature": signature,
        "User-Agent": "Slackbot 1.0 (+https://api.slack.com/robots)",
    }


def post(path: str, body: bytes, content_type: str) -> dict:
    request = urllib.request.Request(
        f"{base_url}{path}",
        data=body,
        headers=signed_headers(body, content_type),
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        payload = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"{path} failed with HTTP {exc.code}: {payload}") from exc


def get_json(path: str) -> dict:
    with urllib.request.urlopen(f"{base_url}{path}", timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def send_command(text: str) -> dict:
    body = urllib.parse.urlencode(
        {
            "command": "/agent",
            "text": text,
            "channel_id": "CMOCKPROJECT",
            "user_id": "UMOCKREQUESTER",
        }
    ).encode("utf-8")
    return post("/slack/commands", body, "application/x-www-form-urlencoded")


def approve(approval: dict) -> dict:
    value = json.dumps(
        {"approval_id": approval["approval_id"], "task_id": approval["task_id"]}
    )
    payload = {
        "type": "block_actions",
        "user": {"id": "UMOCKAPPROVER"},
        "actions": [{"action_id": "approve_action", "value": value}],
    }
    body = urllib.parse.urlencode({"payload": json.dumps(payload)}).encode("utf-8")
    return post("/slack/interactions", body, "application/x-www-form-urlencoded")


def github_issue_for_task(task_id: str) -> dict | None:
    repo = values.get("GITHUB_REPO")
    if not repo:
        return None
    query = urllib.parse.quote(f'repo:{repo} is:issue "Slack-Agent-Task: {task_id}"')
    request = urllib.request.Request(
        f"https://api.github.com/search/issues?q={query}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "slack-agent-team-mock-project",
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    items = payload.get("items", [])
    return items[0] if items else None


run_id = time.strftime("mock-%Y%m%d-%H%M%S")
project_name = f"Agent Team Mock Project {run_id}"

ticket_text = (
    f"ticket {project_name}: build an export approval workflow that starts in "
    "Slack, creates a clean backlog item, queues a GitHub issue, and tracks "
    "the work on the local Notion-style board. Acceptance criteria: Slack "
    "request is captured, GitHub issue exists, approval flow is auditable."
)
plan_text = (
    f"plan feature for {project_name} with acceptance criteria covering "
    "Slack intake, Cursor implementation handoff, GitHub issue creation, "
    "release approval, and backlog visibility"
)
codex_text = (
    f"codex implement {project_name}: prepare the code handoff for the "
    "export approval workflow, including tests, PR title, and rollout notes"
)
gemini_text = (
    f"gemini compare architecture options for {project_name}: Slack command "
    "intake, GitHub issue bridge, local board state, and Notion database setup"
)
claude_text = (
    f"claude draft a product memo for {project_name}: explain the user "
    "workflow, agent responsibilities, acceptance criteria, and M1 signoff"
)
release_text = (
    f"release {project_name}: prepare release notes and request deployment "
    "approval for the mock export approval workflow"
)

ticket_response = send_command(ticket_text)
plan_response = send_command(plan_text)
codex_response = send_command(codex_text)
gemini_response = send_command(gemini_text)
claude_response = send_command(claude_text)
release_response = send_command(release_text)

tasks = get_json("/tasks")["tasks"]
mock_tasks = [task for task in tasks if run_id in task["source_text"]]
ticket_task = next(task for task in mock_tasks if task["source_text"] == ticket_text)
plan_task = next(task for task in mock_tasks if task["source_text"] == plan_text)
codex_task = next(task for task in mock_tasks if task["source_text"] == codex_text)
gemini_task = next(task for task in mock_tasks if task["source_text"] == gemini_text)
claude_task = next(task for task in mock_tasks if task["source_text"] == claude_text)
release_task = next(task for task in mock_tasks if task["source_text"] == release_text)

approvals = get_json("/approvals")["approvals"]
pending = [
    approval
    for approval in approvals
    if approval["task_id"] == release_task["task_id"]
    and approval["status"] == "pending"
]
approval_result = approve(pending[0]) if pending else {"text": "No pending approval found."}

board = get_json("/board")["board"]
audit = get_json("/audit")["events"]


def complete_event_for(task_id: str) -> dict | None:
    events = [
        event
        for event in audit
        if event["task_id"] == task_id and event["action"] == "complete_task"
    ]
    return events[-1] if events else None


def action_for(task_id: str, action_type: str) -> dict | None:
    event = complete_event_for(task_id)
    if not event:
        return None
    return next(
        (
            action
            for action in event["details"].get("actions", [])
            if action.get("action_type") == action_type
        ),
        None,
    )


github_action = None
notion_action = None
ticket_event = complete_event_for(ticket_task["task_id"])
if ticket_event:
    for action in ticket_event["details"].get("actions", []):
        if action.get("action_type") == "create_issue":
            github_action = action
        if action.get("action_type") == "create_notion_card":
            notion_action = action
codex_action = action_for(codex_task["task_id"], "prepare_pull_request")
gemini_action = action_for(gemini_task["task_id"], "write_analysis")
claude_action = action_for(claude_task["task_id"], "write_product_memo")

issue = None
if github_action and github_action["payload"].get("mode") == "ssh-bridge" and not skip_github_wait:
    deadline = time.time() + github_wait_seconds
    while time.time() < deadline:
        issue = github_issue_for_task(ticket_task["task_id"])
        if issue:
            break
        time.sleep(10)

summary = {
    "run_id": run_id,
    "project_name": project_name,
    "agents": {
        "backlogger": ticket_task["task_id"],
        "grace": plan_task["task_id"],
        "codex": codex_task["task_id"],
        "gemini": gemini_task["task_id"],
        "claude": claude_task["task_id"],
        "releaser": release_task["task_id"],
    },
    "task_statuses": {
        task["assigned_agent"]: task["status"]
        for task in mock_tasks
    },
    "release_approval_result": approval_result.get("text", ""),
    "board_counts": {status: len(cards) for status, cards in board.items()},
    "github_mode": (github_action or {}).get("payload", {}).get("mode"),
    "github_request_path": (github_action or {}).get("payload", {}).get("request_path"),
    "github_issue_url": issue.get("html_url") if issue else None,
    "codex_pr_mode": (codex_action or {}).get("payload", {}).get("mode"),
    "codex_branch": (codex_action or {}).get("payload", {}).get("branch_name"),
    "gemini_note_path": (gemini_action or {}).get("payload", {}).get("note_path"),
    "claude_note_path": (claude_action or {}).get("payload", {}).get("note_path"),
    "notion_mode": (notion_action or {}).get("payload", {}).get("mode"),
    "notion_database_configured": bool(values.get("NOTION_DATABASE_ID")),
    "team_flow": [
        "Backlogger shaped the Slack request into a backlog card",
        "Grace drafted the feature plan",
        "Codex prepared the implementation PR handoff",
        "Gemini wrote the tradeoff analysis",
        "Claude wrote the product memo",
        "Releaser created the deployment approval",
        "Human approval callback signed off the release",
        "GitHub bridge created or queued the external issue",
    ],
    "ticket_response_sample": ticket_response.get("text", "")[:160],
    "plan_response_sample": plan_response.get("text", "")[:160],
    "codex_response_sample": codex_response.get("text", "")[:160],
    "gemini_response_sample": gemini_response.get("text", "")[:160],
    "claude_response_sample": claude_response.get("text", "")[:160],
    "release_response_sample": release_response.get("text", "")[:160],
}

print(json.dumps(summary, indent=2))
'@

Push-Location $projectRoot
try {
    $script | python - $BaseUrl $GitHubWaitSeconds $SkipGitHubWait.IsPresent
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
finally {
    Pop-Location
}
