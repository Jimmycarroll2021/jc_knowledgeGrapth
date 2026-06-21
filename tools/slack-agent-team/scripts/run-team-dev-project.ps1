param(
    [string]$BaseUrl = "http://127.0.0.1:8088",
    [string]$SlackChannelId = "",
    [int]$GitHubWaitSeconds = 180,
    [switch]$PostToSlack,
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
slack_channel_id = sys.argv[2].strip()
if slack_channel_id == "-":
    slack_channel_id = ""
github_wait_seconds = int(sys.argv[3])
post_to_slack = sys.argv[4].lower() == "true"
skip_github_wait = sys.argv[5].lower() == "true"

values = {}
for raw in (root / ".env").read_text(encoding="utf-8-sig").splitlines():
    if "=" in raw and not raw.strip().startswith("#"):
        key, value = raw.split("=", 1)
        values[key.strip()] = value.strip()

secret = values.get("SLACK_SIGNING_SECRET")
if not secret:
    raise SystemExit("SLACK_SIGNING_SECRET is missing from .env")

slack_bot_token = values.get("SLACK_BOT_TOKEN", "")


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


def slack_post(text: str, thread_ts: str | None = None) -> dict:
    if not post_to_slack:
        return {"ok": True, "skipped": True}
    if not slack_bot_token:
        raise SystemExit("SLACK_BOT_TOKEN is missing from .env")
    if not slack_channel_id:
        raise SystemExit("-SlackChannelId is required when -PostToSlack is used")
    payload = {"channel": slack_channel_id, "text": text}
    if thread_ts:
        payload["thread_ts"] = thread_ts
    request = urllib.request.Request(
        "https://slack.com/api/chat.postMessage",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {slack_bot_token}",
            "Content-Type": "application/json; charset=utf-8",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.loads(response.read().decode("utf-8"))
    if not result.get("ok"):
        raise SystemExit(f"Slack post failed: {json.dumps(result, indent=2)}")
    return result


def send_command(text: str, thread_ts: str) -> dict:
    body = urllib.parse.urlencode(
        {
            "command": "/agent",
            "text": text,
            "channel_id": "CTEAMDEV",
            "user_id": "UTEAMREQUESTER",
            "thread_ts": thread_ts,
        }
    ).encode("utf-8")
    return post("/slack/commands", body, "application/x-www-form-urlencoded")


def approve(approval: dict) -> dict:
    value = json.dumps(
        {"approval_id": approval["approval_id"], "task_id": approval["task_id"]}
    )
    payload = {
        "type": "block_actions",
        "user": {"id": "UTEAMAPPROVER"},
        "actions": [{"action_id": "approve_action", "value": value}],
    }
    body = urllib.parse.urlencode({"payload": json.dumps(payload)}).encode("utf-8")
    return post("/slack/interactions", body, "application/x-www-form-urlencoded")


def find_task(text: str, thread_ts: str) -> dict:
    tasks = get_json("/tasks")["tasks"]
    matches = [
        task
        for task in tasks
        if task["source_text"] == text and task.get("thread_ts") == thread_ts
    ]
    if not matches:
        raise SystemExit(f"Could not find task for command: {text[:120]}")
    return sorted(matches, key=lambda task: task["created_at"])[-1]


def complete_event_for(task_id: str) -> dict | None:
    audit = get_json("/audit")["events"]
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


def all_actions(task_id: str) -> list[dict]:
    event = complete_event_for(task_id)
    if not event:
        return []
    return list(event["details"].get("actions", []))


def github_issue_for_task(task_id: str) -> dict | None:
    repo = values.get("GITHUB_REPO")
    if not repo:
        return None
    query = urllib.parse.quote(f'repo:{repo} is:issue "Slack-Agent-Task: {task_id}"')
    request = urllib.request.Request(
        f"https://api.github.com/search/issues?q={query}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "slack-agent-team-team-dev-project",
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    items = payload.get("items", [])
    return items[0] if items else None


def wait_for_github_issue(task_id: str) -> dict | None:
    if skip_github_wait:
        return None
    deadline = time.time() + github_wait_seconds
    while time.time() < deadline:
        issue = github_issue_for_task(task_id)
        if issue:
            return issue
        time.sleep(10)
    return None


def compact(text: str, limit: int = 180) -> str:
    line = " ".join(str(text or "").split())
    return line[:limit]


def rel_path(path: str | None) -> str | None:
    if not path:
        return None
    return path.replace("/app/", "./")


def record(
    messages: list[dict],
    speaker: str,
    text: str,
    slack_parent_ts: str | None = None,
) -> None:
    messages.append({"speaker": speaker, "text": text})
    if post_to_slack and slack_parent_ts:
        slack_post(f"*{speaker}*\n{text}", slack_parent_ts)


def task_statuses_for_thread(thread_ts: str) -> dict[str, str]:
    tasks = get_json("/tasks")["tasks"]
    return {
        task["assigned_agent"]: task["status"]
        for task in tasks
        if task.get("thread_ts") == thread_ts
    }


run_id = time.strftime("team-%Y%m%d-%H%M%S")
thread_ts = f"team-thread-{run_id}"
project_name = f"Agent Team End-to-End Project {run_id}"
messages: list[dict] = []
slack_parent_ts = None

if post_to_slack:
    parent = slack_post(
        (
            f":satellite: *Live Slack Agent Team smoke started*\n"
            f"Project: `{project_name}`\n"
            f"Backend thread id: `{thread_ts}`\n"
            "The agent handoffs will appear as replies in this thread."
        )
    )
    slack_parent_ts = parent["ts"]

ticket_text = (
    f"ticket {project_name}: build a customer export approval workflow. "
    "The workflow starts from a Slack request, creates a clean backlog item, "
    "writes the project card to Notion, queues a GitHub implementation issue, "
    "hands product context to Claude, tradeoff analysis to Gemini, implementation "
    "planning to Grace and Codex, then asks Releaser for human deployment approval. "
    "Acceptance criteria: shared thread is preserved, GitHub issue exists, Notion "
    "cards exist, agent docs are written, release approval is auditable."
)
record(
    messages,
    "Human",
    f"Start mock project in shared thread {thread_ts}: {ticket_text}",
    slack_parent_ts,
)
send_command(ticket_text, thread_ts)
ticket_task = find_task(ticket_text, thread_ts)
ticket_event = complete_event_for(ticket_task["task_id"])
notion_action = action_for(ticket_task["task_id"], "create_notion_card")
github_action = action_for(ticket_task["task_id"], "create_issue")
notion_url = (notion_action or {}).get("payload", {}).get("page_url")
github_request_path = (github_action or {}).get("payload", {}).get("request_path")
record(
    messages,
    "Backlogger",
    (
        f"{ticket_event['details']['summary']} Handoff: Notion={notion_url}; "
        f"GitHub bridge request={github_request_path}; next Gemini and Claude should "
        "use this ticket as the source of truth."
    ),
    slack_parent_ts,
)

issue = wait_for_github_issue(ticket_task["task_id"])
issue_url = issue.get("html_url") if issue else None

gemini_text = (
    f"gemini review Backlogger handoff for {project_name}. Source task "
    f"{ticket_task['task_id']}; Notion card {notion_url}; GitHub issue "
    f"{issue_url or github_request_path}. Compare architecture options for Slack intake, "
    "Notion board sync, GitHub issue bridge, approval audit trail, and agent handovers. "
    "Recommend what Claude and Grace should use next."
)
record(messages, "Backlogger -> Gemini", compact(gemini_text, 260), slack_parent_ts)
send_command(gemini_text, thread_ts)
gemini_task = find_task(gemini_text, thread_ts)
gemini_event = complete_event_for(gemini_task["task_id"])
gemini_action = action_for(gemini_task["task_id"], "write_analysis")
gemini_note = (gemini_action or {}).get("payload", {}).get("note_path")
record(
    messages,
    "Gemini",
    (
        f"{gemini_event['details']['summary']} Handoff: analysis note={rel_path(gemini_note)}; "
        "recommend Claude turn this into product scope and Grace turn it into a plan."
    ),
    slack_parent_ts,
)

claude_text = (
    f"claude use Backlogger task {ticket_task['task_id']} and Gemini analysis "
    f"{rel_path(gemini_note)} for {project_name}. Draft the product memo, agent "
    "responsibilities, acceptance criteria, and M1 signoff expectations. Hand the "
    "scope to Grace and Codex."
)
record(messages, "Gemini -> Claude", compact(claude_text, 260), slack_parent_ts)
send_command(claude_text, thread_ts)
claude_task = find_task(claude_text, thread_ts)
claude_event = complete_event_for(claude_task["task_id"])
claude_action = action_for(claude_task["task_id"], "write_product_memo")
claude_note = (claude_action or {}).get("payload", {}).get("note_path")
record(
    messages,
    "Claude",
    (
        f"{claude_event['details']['summary']} Handoff: product memo={rel_path(claude_note)}; "
        "Grace should convert this scope into implementation steps, then Codex should prepare the PR handoff."
    ),
    slack_parent_ts,
)

plan_text = (
    f"plan feature for {project_name}. Use Backlogger task {ticket_task['task_id']}, "
    f"Notion card {notion_url}, GitHub issue {issue_url or github_request_path}, "
    f"Gemini note {rel_path(gemini_note)}, and Claude memo {rel_path(claude_note)}. "
    "Create the implementation plan, acceptance criteria, backlog visibility handoff, "
    "and PR preparation notes."
)
record(messages, "Claude -> Grace", compact(plan_text, 260), slack_parent_ts)
send_command(plan_text, thread_ts)
grace_task = find_task(plan_text, thread_ts)
grace_event = complete_event_for(grace_task["task_id"])
grace_notion_action = action_for(grace_task["task_id"], "create_notion_card")
grace_pr_action = action_for(grace_task["task_id"], "prepare_pull_request")
grace_notion_url = (grace_notion_action or {}).get("payload", {}).get("page_url")
grace_branch = (grace_pr_action or {}).get("payload", {}).get("branch_name")
record(
    messages,
    "Grace",
    (
        f"{grace_event['details']['summary']} Handoff: plan card={grace_notion_url}; "
        f"PR branch proposal={grace_branch}; Codex should turn the plan into implementation handoff."
    ),
    slack_parent_ts,
)

codex_text = (
    f"codex implement {project_name}. Use GitHub issue {issue_url or github_request_path}, "
    f"Backlogger Notion card {notion_url}, Grace plan card {grace_notion_url}, "
    f"Gemini analysis {rel_path(gemini_note)}, and Claude memo {rel_path(claude_note)}. "
    "Prepare implementation steps, tests, PR title, rollout notes, and hand to Releaser."
)
record(messages, "Grace -> Codex", compact(codex_text, 260), slack_parent_ts)
send_command(codex_text, thread_ts)
codex_task = find_task(codex_text, thread_ts)
codex_event = complete_event_for(codex_task["task_id"])
codex_pr_action = action_for(codex_task["task_id"], "prepare_pull_request")
codex_branch = (codex_pr_action or {}).get("payload", {}).get("branch_name")
record(
    messages,
    "Codex",
    (
        f"{codex_event['details']['summary']} Handoff: branch proposal={codex_branch}; "
        "Releaser should prepare changelog, deployment approval, and final audit."
    ),
    slack_parent_ts,
)

release_text = (
    f"release {project_name}. Use Codex branch {codex_branch}, Grace branch {grace_branch}, "
    f"GitHub issue {issue_url or github_request_path}, Notion cards {notion_url} and "
    f"{grace_notion_url}, Gemini note {rel_path(gemini_note)}, and Claude memo "
    f"{rel_path(claude_note)}. Prepare release notes and request deployment approval."
)
record(messages, "Codex -> Releaser", compact(release_text, 260), slack_parent_ts)
send_command(release_text, thread_ts)
release_task = find_task(release_text, thread_ts)
release_event = complete_event_for(release_task["task_id"])
release_actions = all_actions(release_task["task_id"])
release_approval_action = next(
    (action for action in release_actions if action.get("requires_approval")),
    None,
)
record(
    messages,
    "Releaser",
    (
        f"{release_event['details']['summary']} Handoff: approval required="
        f"{bool(release_approval_action)}."
    ),
    slack_parent_ts,
)

approvals = get_json("/approvals")["approvals"]
pending = [
    approval
    for approval in approvals
    if approval["task_id"] == release_task["task_id"]
    and approval["status"] == "pending"
]
approval_result = approve(pending[0]) if pending else {"text": "No pending approval found."}
record(messages, "Human Approver", approval_result.get("text", ""), slack_parent_ts)

tasks = [
    ticket_task,
    gemini_task,
    claude_task,
    grace_task,
    codex_task,
    release_task,
]
task_ids = {task["assigned_agent"]: task["task_id"] for task in tasks}
statuses = task_statuses_for_thread(thread_ts)
board = get_json("/board")["board"]
integrations = get_json("/integrations")["integrations"]

transcript_path = root / "data" / "docs" / f"team-dev-transcript-{run_id}.md"
transcript_lines = [
    f"# Team Dev Transcript - {run_id}",
    "",
    f"Project: {project_name}",
    f"Shared Slack thread: {thread_ts}",
    "",
    "## End-to-End Result",
    "",
    f"- GitHub issue: {issue_url}",
    f"- Backlogger Notion card: {notion_url}",
    f"- Grace Notion card: {grace_notion_url}",
    f"- Gemini analysis: {rel_path(gemini_note)}",
    f"- Claude memo: {rel_path(claude_note)}",
    f"- Codex branch proposal: {codex_branch}",
    f"- Release approval: {approval_result.get('text', '')}",
    "",
    "## Team Conversation",
    "",
]
for message in messages:
    transcript_lines.extend(
        [
            f"### {message['speaker']}",
            "",
            message["text"],
            "",
        ]
    )

transcript_lines.extend(["## Task Map", ""])
for agent, task_id in task_ids.items():
    transcript_lines.append(f"- {agent}: {task_id} ({statuses.get(agent)})")

transcript_lines.extend(["", "## Detailed Handoffs", ""])
for task in tasks:
    transcript_lines.append(f"### {task['assigned_agent']} - {task['task_id']}")
    transcript_lines.append("")
    transcript_lines.append(f"Request: {task['source_text']}")
    transcript_lines.append("")
    event = complete_event_for(task["task_id"])
    if event:
        transcript_lines.append(f"Summary: {event['details']['summary']}")
        transcript_lines.append("")
    for action in all_actions(task["task_id"]):
        payload = action.get("payload", {})
        bits = []
        if payload.get("page_url"):
            bits.append(f"Notion={payload['page_url']}")
        if payload.get("request_path"):
            bits.append(f"GitHub bridge={payload['request_path']}")
        if payload.get("branch_name"):
            bits.append(f"branch={payload['branch_name']}")
        if payload.get("note_path"):
            bits.append(f"doc={rel_path(payload['note_path'])}")
        if payload.get("changelog_path"):
            bits.append(f"changelog={rel_path(payload['changelog_path'])}")
        if payload.get("mode"):
            bits.append(f"mode={payload['mode']}")
        suffix = f" ({'; '.join(bits)})" if bits else ""
        transcript_lines.append(f"- {action['action_type']}: {action['summary']}{suffix}")
        if payload.get("pull_request_body"):
            for line in payload["pull_request_body"].splitlines():
                transcript_lines.append(f"  {line}")
        if payload.get("release_notes"):
            for line in payload["release_notes"]:
                transcript_lines.append(f"  - {line}")
    transcript_lines.append("")

transcript_path.write_text("\n".join(transcript_lines) + "\n", encoding="utf-8")

summary = {
    "run_id": run_id,
    "project_name": project_name,
    "shared_thread_ts": thread_ts,
    "agents": task_ids,
    "task_statuses": statuses,
    "github_issue_url": issue_url,
    "notion_pages": {
        "backlogger": notion_url,
        "grace": grace_notion_url,
    },
    "codex_branch": codex_branch,
    "grace_branch": grace_branch,
    "gemini_note_path": rel_path(gemini_note),
    "claude_note_path": rel_path(claude_note),
    "release_approval_result": approval_result.get("text", ""),
    "team_transcript_path": str(transcript_path),
    "board_counts": {status: len(cards) for status, cards in board.items()},
    "integrations": integrations,
    "handover_checks": {
        "single_shared_thread": all(task.get("thread_ts") == thread_ts for task in tasks),
        "backlogger_to_gemini": ticket_task["task_id"] in gemini_text,
        "gemini_to_claude": bool(rel_path(gemini_note) and rel_path(gemini_note) in claude_text),
        "claude_to_grace": bool(rel_path(claude_note) and rel_path(claude_note) in plan_text),
        "grace_to_codex": bool(grace_notion_url and grace_notion_url in codex_text),
        "codex_to_releaser": bool(codex_branch and codex_branch in release_text),
        "notion_live": bool(notion_url and grace_notion_url),
        "github_live": bool(issue_url),
    },
}

print(json.dumps(summary, indent=2))
'@

Push-Location $projectRoot
try {
    $channelArg = if ($SlackChannelId) { $SlackChannelId } else { "-" }
    $script | python - $BaseUrl $channelArg $GitHubWaitSeconds $PostToSlack.IsPresent $SkipGitHubWait.IsPresent
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
finally {
    Pop-Location
}
