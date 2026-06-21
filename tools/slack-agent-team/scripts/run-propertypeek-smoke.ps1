param(
    [string]$BaseUrl = "http://127.0.0.1:8088",
    [string]$SlackChannelId = "",
    [switch]$PostToSlack
)

$ErrorActionPreference = "Stop"

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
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
sys.path.insert(0, str(root / "src"))

from slack_agent_team.propertypeek import (  # noqa: E402
    load_propertypeek_context,
    render_story_ticket,
    select_smoke_story,
)
from slack_agent_team.settings import Settings  # noqa: E402

base_url = sys.argv[1].rstrip("/")
slack_channel_id = sys.argv[2].strip()
post_to_slack = sys.argv[3].lower() == "true"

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
            "channel_id": "CPROPERTYPEEK",
            "user_id": "UPROPERTYREQUESTER",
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
        "user": {"id": "UPROPERTYAPPROVER"},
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


def all_actions(task_id: str) -> list[dict]:
    event = complete_event_for(task_id)
    if not event:
        return []
    return list(event["details"].get("actions", []))


def action_for(task_id: str, action_type: str) -> dict | None:
    return next(
        (
            action
            for action in all_actions(task_id)
            if action.get("action_type") == action_type
        ),
        None,
    )


def payload_value(task_id: str, action_type: str, key: str) -> str | None:
    action = action_for(task_id, action_type)
    value = (action or {}).get("payload", {}).get(key)
    return str(value) if value else None


def compact(text: str, limit: int = 220) -> str:
    line = " ".join(str(text or "").split())
    return line[:limit]


def rel_path(path: str | None) -> str:
    if not path:
        return "not available"
    return path.replace("/app/", "./")


def record(messages: list[dict], speaker: str, text: str, slack_parent_ts: str | None) -> None:
    messages.append({"speaker": speaker, "text": text})
    if post_to_slack and slack_parent_ts:
        slack_post(f"*{speaker}*\n{text}", slack_parent_ts)


settings = Settings.from_env(root)
context = load_propertypeek_context(settings)
story = select_smoke_story(context)
run_id = time.strftime("pp-team-%Y%m%d-%H%M%S")
thread_ts = f"propertypeek-thread-{run_id}"
messages: list[dict] = []

slack_parent_ts = None
if post_to_slack:
    parent = slack_post(
        (
            f":house: *PropertyPeek live team smoke started*\n"
            f"Story: `{story.id}` - {story.name}\n"
            f"Backend thread id: `{thread_ts}`\n"
            "The agent handoffs will appear as replies in this thread."
        )
    )
    slack_parent_ts = parent["ts"]

record(
    messages,
    "Human",
    (
        f"Start PropertyPeek smoke `{run_id}`. Active milestone `{context.active_milestone}`, "
        f"M0 `{context.m0_status}`, selected story `{story.id}`."
    ),
    slack_parent_ts,
)
if context.board_only_story_ids:
    record(
        messages,
        "Quality Gate",
        (
            "Reconciliation warning: Board.md contains story ids missing from backlog.yaml: "
            f"{', '.join(context.board_only_story_ids)}."
        ),
        slack_parent_ts,
    )

ticket_text = render_story_ticket(context, story)
send_command(ticket_text, thread_ts)
ticket_task = find_task(ticket_text, thread_ts)
ticket_event = complete_event_for(ticket_task["task_id"])
notion_url = payload_value(ticket_task["task_id"], "create_notion_card", "page_url")
github_request = payload_value(ticket_task["task_id"], "create_issue", "request_path")
github_issue_url = payload_value(ticket_task["task_id"], "create_issue", "issue_url")
github_error = payload_value(ticket_task["task_id"], "create_issue", "error_message")
record(
    messages,
    "Backlogger",
    (
        f"{ticket_event['details']['summary']} Notion={notion_url}; "
        f"GitHub={github_issue_url or github_request or github_error or 'not available'}; "
        f"handoff to Gemini and Claude for {story.supervisor} review context."
    ),
    slack_parent_ts,
)

gemini_text = (
    f"gemini review PropertyPeek story {story.id} ({story.name}). Use backlog {context.backlog_path}, "
    f"Notion card {notion_url}, GitHub {github_issue_url or github_request or github_error}, owner agents {story.agents}, "
    f"supervisor {story.supervisor}. Compare model/data risk, acceptance gates, handoffs, and visibility."
)
record(messages, "Backlogger -> Gemini", compact(gemini_text), slack_parent_ts)
send_command(gemini_text, thread_ts)
gemini_task = find_task(gemini_text, thread_ts)
gemini_event = complete_event_for(gemini_task["task_id"])
gemini_note = payload_value(gemini_task["task_id"], "write_analysis", "note_path")
record(
    messages,
    "Gemini",
    f"{gemini_event['details']['summary']} Analysis note={rel_path(gemini_note)}.",
    slack_parent_ts,
)

claude_text = (
    f"claude write PropertyPeek delivery memo for story {story.id}. Use Gemini note {rel_path(gemini_note)}, "
    f"acceptance {story.acceptance}, owner agents {story.agents}, and supervisor {story.supervisor}. "
    "Cover implementation boundary, evidence paths, review gates, and smoke exclusions."
)
record(messages, "Gemini -> Claude", compact(claude_text), slack_parent_ts)
send_command(claude_text, thread_ts)
claude_task = find_task(claude_text, thread_ts)
claude_event = complete_event_for(claude_task["task_id"])
claude_note = payload_value(claude_task["task_id"], "write_product_memo", "note_path")
record(
    messages,
    "Claude",
    f"{claude_event['details']['summary']} Memo={rel_path(claude_note)}.",
    slack_parent_ts,
)

grace_text = (
    f"plan feature for PropertyPeek {story.id}. Use Backlogger task {ticket_task['task_id']}, "
    f"Notion card {notion_url}, GitHub {github_issue_url or github_request or github_error}, Gemini note {rel_path(gemini_note)}, "
    f"Claude memo {rel_path(claude_note)}, agents {story.agents}, supervisor {story.supervisor}. "
    "Create implementation plan, acceptance criteria, backlog visibility handoff, and PR preparation notes."
)
record(messages, "Claude -> Grace", compact(grace_text), slack_parent_ts)
send_command(grace_text, thread_ts)
grace_task = find_task(grace_text, thread_ts)
grace_event = complete_event_for(grace_task["task_id"])
grace_notion = payload_value(grace_task["task_id"], "create_notion_card", "page_url")
grace_branch = payload_value(grace_task["task_id"], "prepare_pull_request", "branch_name")
record(
    messages,
    "Grace",
    (
        f"{grace_event['details']['summary']} Plan card={grace_notion}; "
        f"branch={grace_branch}."
    ),
    slack_parent_ts,
)

codex_text = (
    f"codex implement PropertyPeek {story.id}. Use GitHub {github_issue_url or github_request or github_error}, "
    f"Backlogger card {notion_url}, Grace plan {grace_notion}, Gemini {rel_path(gemini_note)}, "
    f"Claude {rel_path(claude_note)}, owner agents {story.agents}, supervisor {story.supervisor}. "
    "Prepare implementation steps, tests, PR title, rollout notes, and hand to Releaser."
)
record(messages, "Grace -> Codex", compact(codex_text), slack_parent_ts)
send_command(codex_text, thread_ts)
codex_task = find_task(codex_text, thread_ts)
codex_event = complete_event_for(codex_task["task_id"])
codex_branch = payload_value(codex_task["task_id"], "prepare_pull_request", "branch_name")
record(
    messages,
    "Codex",
    f"{codex_event['details']['summary']} Branch proposal={codex_branch}.",
    slack_parent_ts,
)

release_text = (
    f"release PropertyPeek {story.id}. Use Codex branch {codex_branch}, Grace branch {grace_branch}, "
    f"GitHub {github_issue_url or github_request or github_error}, Notion cards {notion_url} and {grace_notion}, "
    f"Gemini note {rel_path(gemini_note)}, and Claude memo {rel_path(claude_note)}. "
    "Prepare release notes and request deployment approval."
)
record(messages, "Codex -> Releaser", compact(release_text), slack_parent_ts)
send_command(release_text, thread_ts)
release_task = find_task(release_text, thread_ts)
release_event = complete_event_for(release_task["task_id"])
record(
    messages,
    "Releaser",
    f"{release_event['details']['summary']} Approval should be pending.",
    slack_parent_ts,
)

approvals = get_json("/approvals")["approvals"]
pending = [
    approval
    for approval in approvals
    if approval["task_id"] == release_task["task_id"] and approval["status"] == "pending"
]
approval_result = approve(pending[0]) if pending else {"text": "No pending approval found."}
record(messages, "Human Approver", approval_result.get("text", ""), slack_parent_ts)

transcript_path = root / "data" / "docs" / f"propertypeek-direct-transcript-{run_id}.md"
lines = [
    f"# PropertyPeek Direct Team Transcript - {run_id}",
    "",
    f"Story: {story.id} - {story.name}",
    f"Shared Slack thread: {thread_ts}",
f"Notion: {notion_url}",
f"GitHub: {github_issue_url or github_request or github_error or 'not available'}",
    "",
    "## Team Conversation",
    "",
]
for message in messages:
    lines.extend([f"### {message['speaker']}", "", message["text"], ""])
transcript_path.write_text("\n".join(lines), encoding="utf-8")

record(
    messages,
    "Smoke Result",
    (
        "PropertyPeek direct live team smoke completed.\n"
        f"Story: `{story.id}`\n"
        f"Notion: {notion_url}\n"
        f"Plan: {grace_notion}\n"
        f"GitHub: {github_issue_url or github_request or github_error or 'not available'}\n"
        f"Transcript: `{transcript_path}`"
    ),
    slack_parent_ts,
)

summary = {
    "run_id": run_id,
    "story_id": story.id,
    "story_name": story.name,
    "thread_ts": thread_ts,
    "notion_url": notion_url,
    "grace_notion_url": grace_notion,
    "github": github_issue_url or github_request or github_error,
    "codex_branch": codex_branch,
    "grace_branch": grace_branch,
    "transcript_path": str(transcript_path),
    "board_only_story_ids": context.board_only_story_ids,
}
print(json.dumps(summary, indent=2))
'@

Push-Location $ProjectRoot
try {
    $channelArg = if ($SlackChannelId) { $SlackChannelId } else { "" }
    $script | python - $BaseUrl $channelArg $PostToSlack.IsPresent
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
finally {
    Pop-Location
}
