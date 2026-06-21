from __future__ import annotations

import io
import json
import re
import threading
import time
import traceback
from dataclasses import asdict
from html import escape
from http import HTTPStatus
from typing import Any, Callable

import httpx

from .agents import AGENT_PROFILES
from .propertypeek import (
    load_propertypeek_context,
    render_story_ticket,
    select_smoke_story,
)
from .schemas import ApprovalStatus, WorkItemStatus
from .orchestrator import Orchestrator
from .schemas import IncomingRequest
from .settings import Settings
from .slack_support import SlackApiClient, parse_form_body, verify_slack_signature
from .storage import Storage


class SlackAgentTeamApp:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.storage = Storage(settings.database_path)
        self.slack_client = SlackApiClient(settings)
        self.orchestrator = Orchestrator(
            settings=settings,
            storage=self.storage,
            slack_client=self.slack_client,
        )

    def __call__(
        self,
        environ: dict[str, Any],
        start_response: Callable[[str, list[tuple[str, str]]], None],
    ) -> list[bytes]:
        method = environ.get("REQUEST_METHOD", "GET").upper()
        path = environ.get("PATH_INFO", "/")
        body = self._read_body(environ)

        try:
            if method == "POST" and path == "/slack/events" and _is_url_verification(body):
                return self._handle_slack_events(start_response, body)
            if path.startswith("/slack/") and method == "POST":
                self._verify_slack_request(environ, body)

            if method == "GET" and path == "/":
                return self._html_response(start_response, HTTPStatus.OK, self._render_dashboard())
            if method == "GET" and path == "/healthz":
                return self._json_response(start_response, HTTPStatus.OK, {"status": "ok"})
            if method == "GET" and path == "/tasks":
                tasks = [asdict(task) for task in self.storage.list_tasks()]
                return self._json_response(start_response, HTTPStatus.OK, {"tasks": tasks})
            if method == "GET" and path == "/approvals":
                approvals = [asdict(approval) for approval in self.storage.list_approvals()]
                return self._json_response(
                    start_response,
                    HTTPStatus.OK,
                    {"approvals": approvals},
                )
            if method == "GET" and path == "/board":
                board = {
                    status.value: [
                        asdict(work_item)
                        for work_item in self.storage.list_work_items(status=status)
                    ]
                    for status in WorkItemStatus
                }
                return self._json_response(start_response, HTTPStatus.OK, {"board": board})
            if method == "GET" and path == "/audit":
                return self._json_response(
                    start_response,
                    HTTPStatus.OK,
                    {"events": self.storage.list_audit_events()},
                )
            if method == "GET" and path == "/integrations":
                return self._json_response(
                    start_response,
                    HTTPStatus.OK,
                    {"integrations": self._integration_statuses()},
                )
            if method == "GET" and path == "/propertypeek/status":
                return self._handle_propertypeek_status(start_response)
            if method == "POST" and path == "/slack/events":
                return self._handle_slack_events(start_response, body)
            if method == "POST" and path == "/slack/commands":
                return self._handle_slack_commands(start_response, body)
            if method == "POST" and path == "/slack/interactions":
                return self._handle_slack_interactions(start_response, body)
            return self._json_response(
                start_response,
                HTTPStatus.NOT_FOUND,
                {"error": f"Unknown route {method} {path}"},
            )
        except PermissionError as exc:
            return self._json_response(
                start_response,
                HTTPStatus.UNAUTHORIZED,
                {"error": str(exc)},
            )
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            return self._json_response(
                start_response,
                HTTPStatus.INTERNAL_SERVER_ERROR,
                {"error": str(exc)},
            )

    def _read_body(self, environ: dict[str, Any]) -> bytes:
        length = int(environ.get("CONTENT_LENGTH") or 0)
        stream = environ.get("wsgi.input") or io.BytesIO()
        return stream.read(length)

    def _verify_slack_request(self, environ: dict[str, Any], body: bytes) -> None:
        if self.settings.allow_insecure_local and self.settings.app_env in {
            "development",
            "test",
        }:
            return
        secret = self.settings.slack_signing_secret
        if not secret:
            raise PermissionError("SLACK_SIGNING_SECRET is required.")
        signature = environ.get("HTTP_X_SLACK_SIGNATURE")
        timestamp = environ.get("HTTP_X_SLACK_REQUEST_TIMESTAMP")
        if not signature or not timestamp:
            raise PermissionError("Missing Slack signature headers.")
        if not verify_slack_signature(
            signing_secret=secret,
            timestamp=timestamp,
            body=body,
            signature=signature,
        ):
            raise PermissionError("Slack signature verification failed.")

    def _handle_slack_events(
        self,
        start_response: Callable[[str, list[tuple[str, str]]], None],
        body: bytes,
    ) -> list[bytes]:
        payload = json.loads(body.decode("utf-8"))
        if payload.get("type") == "url_verification":
            return self._json_response(
                start_response,
                HTTPStatus.OK,
                {"challenge": payload["challenge"]},
            )

        event = payload.get("event", {})
        if event.get("type") not in {"app_mention", "message"}:
            return self._json_response(start_response, HTTPStatus.OK, {"ok": True})
        if event.get("subtype") or event.get("bot_id") or not event.get("text", "").strip():
            return self._json_response(start_response, HTTPStatus.OK, {"ok": True})

        request = IncomingRequest(
            source="event",
            channel_id=event.get("channel", payload.get("channel_id", "")),
            user_id=event.get("user", payload.get("authorizations", [{}])[0].get("user_id", "unknown")),
            text=event.get("text", ""),
            thread_ts=event.get("thread_ts") or event.get("ts"),
            raw_payload=payload,
        )
        self.orchestrator.handle_request(request)
        return self._json_response(start_response, HTTPStatus.OK, {"ok": True})

    def _handle_slack_commands(
        self,
        start_response: Callable[[str, list[tuple[str, str]]], None],
        body: bytes,
    ) -> list[bytes]:
        form = parse_form_body(body)
        normalized_text = form.get("text", "").strip().lower()
        if normalized_text in {
            "live smoke",
            "live team",
            "live team smoke",
            "smoke live",
            "team smoke",
        }:
            return self._handle_live_team_smoke(start_response, form)
        if normalized_text in {
            "pp smoke",
            "pp live smoke",
            "propertypeek smoke",
            "propertypeek live smoke",
            "live propertypeek smoke",
        }:
            return self._handle_propertypeek_live_smoke(start_response, form)

        request = IncomingRequest(
            source="command",
            channel_id=form.get("channel_id", ""),
            user_id=form.get("user_id", "unknown"),
            text=form.get("text", ""),
            thread_ts=form.get("thread_ts") or None,
            command=form.get("command"),
            raw_payload=form,
        )
        response = self.orchestrator.handle_request(request)
        return self._json_response(start_response, HTTPStatus.OK, response)

    def _handle_propertypeek_status(
        self,
        start_response: Callable[[str, list[tuple[str, str]]], None],
    ) -> list[bytes]:
        context = load_propertypeek_context(self.settings)
        payload = context.summary()
        payload["smoke_story"] = select_smoke_story(context).id
        payload["github_repo"] = self.settings.github_repo
        payload["notion_database_configured"] = bool(self.settings.notion_database_id)
        return self._json_response(start_response, HTTPStatus.OK, payload)

    def _handle_live_team_smoke(
        self,
        start_response: Callable[[str, list[tuple[str, str]]], None],
        form: dict[str, str],
    ) -> list[bytes]:
        response_url = form.get("response_url")
        if not response_url:
            return self._json_response(
                start_response,
                HTTPStatus.BAD_REQUEST,
                {
                    "response_type": "ephemeral",
                    "text": "Slack did not include a response_url, so I cannot post the live team conversation.",
                },
            )

        thread = threading.Thread(
            target=self._run_live_team_smoke,
            args=(dict(form),),
            daemon=True,
        )
        thread.start()
        return self._json_response(
            start_response,
            HTTPStatus.OK,
            {
                "response_type": "in_channel",
                "text": (
                    "*Slack Agent Team live smoke started.*\n"
                    "Backlogger, Gemini, Claude, Grace, Codex, and Releaser will post the handoff flow here."
                ),
            },
        )

    def _handle_propertypeek_live_smoke(
        self,
        start_response: Callable[[str, list[tuple[str, str]]], None],
        form: dict[str, str],
    ) -> list[bytes]:
        response_url = form.get("response_url")
        if not response_url:
            return self._json_response(
                start_response,
                HTTPStatus.BAD_REQUEST,
                {
                    "response_type": "ephemeral",
                    "text": "Slack did not include a response_url, so I cannot post the live PropertyPeek team conversation.",
                },
            )

        thread = threading.Thread(
            target=self._run_propertypeek_live_smoke,
            args=(dict(form),),
            daemon=True,
        )
        thread.start()
        return self._json_response(
            start_response,
            HTTPStatus.OK,
            {
                "response_type": "in_channel",
                "text": (
                    "*PropertyPeek live team smoke started.*\n"
                    "The PropertyPeek agent roster will post the handoff flow here."
                ),
            },
        )

    def _handle_slack_interactions(
        self,
        start_response: Callable[[str, list[tuple[str, str]]], None],
        body: bytes,
    ) -> list[bytes]:
        form = parse_form_body(body)
        payload = json.loads(form.get("payload", "{}"))
        response = self.orchestrator.handle_interaction(payload)
        return self._json_response(start_response, HTTPStatus.OK, response)

    def _run_live_team_smoke(self, form: dict[str, str]) -> None:
        response_url = form["response_url"]
        command_thread_ts = form.get("thread_ts") or None
        run_id = time.strftime("live-%Y%m%d-%H%M%S")
        thread_ts = command_thread_ts or f"live-team-{run_id}"
        project_name = f"Slack Live Agent Team Project {run_id}"

        def post(speaker: str, text: str) -> None:
            self._post_slash_response(
                response_url,
                f"*{speaker}*\n{text}",
                thread_ts=command_thread_ts,
            )

    def _run_propertypeek_live_smoke(self, form: dict[str, str]) -> None:
        response_url = form["response_url"]
        command_thread_ts = form.get("thread_ts") or None
        run_id = time.strftime("pp-%Y%m%d-%H%M%S")
        thread_ts = command_thread_ts or f"propertypeek-{run_id}"
        transcript: list[tuple[str, str]] = []

        def post(speaker: str, text: str) -> None:
            transcript.append((speaker, text))
            self._post_slash_response(
                response_url,
                f"*{speaker}*\n{text}",
                thread_ts=command_thread_ts,
            )

        def run_agent(text: str) -> tuple[str, dict[str, Any], list[dict[str, Any]]]:
            request = IncomingRequest(
                source="command",
                channel_id=form.get("channel_id", ""),
                user_id=form.get("user_id", "unknown"),
                text=text,
                thread_ts=thread_ts,
                command="/agent",
                raw_payload=form,
            )
            response = self.orchestrator.handle_request(request)
            task_id = self._task_id_from_response(response.get("text", ""))
            if not task_id:
                raise RuntimeError(f"Could not parse task id from agent response: {response}")
            actions = self._actions_for_task(task_id)
            return task_id, response, actions

        try:
            context = load_propertypeek_context(self.settings)
            story = select_smoke_story(context)
            post(
                "Human",
                (
                    f"Starting PropertyPeek orchestration smoke `{run_id}` for `{story.id}` "
                    f"({story.name}). Active milestone: `{context.active_milestone}`; "
                    f"M0 status: `{context.m0_status}`."
                ),
            )
            if context.board_only_story_ids:
                post(
                    "Quality Gate",
                    (
                        "Reconciliation warning: Board.md mentions story ids not present in "
                        f"backlog.yaml: `{', '.join(context.board_only_story_ids)}`. "
                        "Smoke may continue, but real execution must reconcile backlog.yaml first."
                    ),
                )

            ticket_text = render_story_ticket(context, story)
            backlogger_task, _, backlogger_actions = run_agent(ticket_text)
            backlogger_notion = self._payload_value(backlogger_actions, "create_notion_card", "page_url")
            github_request = self._payload_value(backlogger_actions, "create_issue", "request_path")
            github_live_issue = self._payload_value(backlogger_actions, "create_issue", "issue_url")
            github_error = self._payload_value(backlogger_actions, "create_issue", "error_message")
            post(
                "Backlogger",
                (
                    f"Created PropertyPeek handoff task `{backlogger_task}` for `{story.id}`.\n"
                    f"Notion card: {backlogger_notion or 'not available'}\n"
                    f"GitHub issue: {github_live_issue or 'not available'}\n"
                    f"GitHub bridge request: `{github_request or 'not available'}`\n"
                    f"GitHub error: `{github_error or 'none reported'}`\n"
                    f"Handoff: Gemini checks tradeoffs; Claude scopes; {', '.join(story.agents) or 'owner agent'} owns delivery; {story.supervisor or 'supervisor'} reviews."
                ),
            )

            issue_url = github_live_issue or self._wait_for_github_issue(backlogger_task, timeout_seconds=90)
            if issue_url:
                post("GitHub Bridge", f"Created PropertyPeek issue: {issue_url}")

            gemini_text = (
                f"gemini review PropertyPeek story {story.id} ({story.name}). "
                f"Use backlog source {context.backlog_path}, Notion card {backlogger_notion}, "
                f"GitHub issue {issue_url or github_request or github_error}, owner agents {story.agents}, "
                f"and supervisor {story.supervisor}. Compare data/model risk, acceptance gates, "
                "Notion/GitHub visibility, and handoff risks before implementation."
            )
            post("Backlogger -> Gemini", gemini_text)
            gemini_task, _, gemini_actions = run_agent(gemini_text)
            gemini_note = self._payload_value(gemini_actions, "write_analysis", "note_path")
            post(
                "Gemini",
                (
                    f"Completed PropertyPeek tradeoff analysis in `{gemini_task}`.\n"
                    f"Analysis note: `{self._container_path_to_local(gemini_note)}`\n"
                    "Handoff: Claude should turn this into a delivery memo grounded in the Agile source files."
                ),
            )

            claude_text = (
                f"claude write PropertyPeek delivery memo for story {story.id}. "
                f"Use Gemini note {self._container_path_to_local(gemini_note)}, backlog {context.backlog_path}, "
                f"acceptance {story.acceptance}, owner agents {story.agents}, and supervisor {story.supervisor}. "
                "Cover product intent, implementation boundary, evidence paths, review gates, and what must not run in smoke."
            )
            post("Gemini -> Claude", claude_text)
            claude_task, _, claude_actions = run_agent(claude_text)
            claude_note = self._payload_value(claude_actions, "write_product_memo", "note_path")
            post(
                "Claude",
                (
                    f"Drafted PropertyPeek delivery memo in `{claude_task}`.\n"
                    f"Memo: `{self._container_path_to_local(claude_note)}`\n"
                    "Handoff: Grace plans the implementation and Codex prepares the PR handoff."
                ),
            )

            grace_text = (
                f"plan feature for PropertyPeek {story.id}. Use Notion card {backlogger_notion}, "
                f"GitHub issue {issue_url or github_request or github_error}, Gemini note "
                f"{self._container_path_to_local(gemini_note)}, Claude memo "
                f"{self._container_path_to_local(claude_note)}, agents {story.agents}, "
                f"supervisor {story.supervisor}, and acceptance {story.acceptance}. "
                "Create the implementation plan, acceptance criteria, backlog visibility handoff, and PR preparation notes."
            )
            post("Claude -> Grace", grace_text)
            grace_task, _, grace_actions = run_agent(grace_text)
            grace_notion = self._payload_value(grace_actions, "create_notion_card", "page_url")
            grace_branch = self._payload_value(grace_actions, "prepare_pull_request", "branch_name")
            post(
                "Grace",
                (
                    f"Planned PropertyPeek implementation in `{grace_task}`.\n"
                    f"Plan card: {grace_notion or 'not available'}\n"
                    f"PR branch proposal: `{grace_branch or 'not available'}`\n"
                    "Handoff: Codex prepares implementation steps, tests, rollout notes, and review handoff."
                ),
            )

            codex_text = (
                f"codex implement PropertyPeek {story.id}. Use GitHub issue "
                f"{issue_url or github_request or github_error}, Backlogger card {backlogger_notion}, "
                f"Grace plan card {grace_notion}, Gemini analysis {self._container_path_to_local(gemini_note)}, "
                f"Claude memo {self._container_path_to_local(claude_note)}, owner agents {story.agents}, "
                f"and supervisor {story.supervisor}. Prepare implementation steps, tests, PR title, rollout notes, "
                "and hand to Releaser. Do not execute real training/scraping/migrations in this smoke."
            )
            post("Grace -> Codex", codex_text)
            codex_task, _, codex_actions = run_agent(codex_text)
            codex_branch = self._payload_value(codex_actions, "prepare_pull_request", "branch_name")
            post(
                "Codex",
                (
                    f"Prepared PropertyPeek implementation handoff in `{codex_task}`.\n"
                    f"Branch proposal: `{codex_branch or 'not available'}`\n"
                    f"Handoff: Releaser should summarize deployment risk and route {story.supervisor or 'supervisor'} review."
                ),
            )

            release_text = (
                f"release PropertyPeek {story.id}. Use Codex branch {codex_branch}, Grace branch {grace_branch}, "
                f"GitHub issue {issue_url or github_request or github_error}, Notion cards {backlogger_notion} "
                f"and {grace_notion}, Gemini note {self._container_path_to_local(gemini_note)}, and Claude memo "
                f"{self._container_path_to_local(claude_note)}. Prepare release notes and request deployment approval."
            )
            post("Codex -> Releaser", release_text)
            release_task, _, release_actions = run_agent(release_text)
            approval_action = next(
                (action for action in release_actions if action.get("requires_approval")),
                None,
            )
            post(
                "Releaser",
                (
                    f"Prepared PropertyPeek release task `{release_task}`.\n"
                    f"Approval required: `{bool(approval_action)}`"
                ),
            )

            approval = next(
                (
                    approval
                    for approval in self.storage.list_approvals(limit=20)
                    if approval.task_id == release_task
                    and approval.status == ApprovalStatus.PENDING
                ),
                None,
            )
            if approval:
                decision = self.orchestrator.handle_interaction(
                    {
                        "user": {"id": form.get("user_id", "unknown")},
                        "actions": [
                            {
                                "action_id": "approve_action",
                                "value": json.dumps(
                                    {
                                        "approval_id": approval.approval_id,
                                        "task_id": release_task,
                                    }
                                ),
                            }
                        ],
                    }
                )
                post("Human Approver", decision.get("text", "Approval completed."))

            transcript_path = self._write_propertypeek_transcript(
                run_id=run_id,
                thread_ts=thread_ts,
                story_id=story.id,
                messages=transcript,
                github=issue_url or github_request or github_error or "",
                notion=backlogger_notion or "",
            )
            post(
                "Smoke Result",
                (
                    "PropertyPeek end-to-end live team smoke completed.\n"
                    f"Story: `{story.id}`\n"
                    f"Thread id: `{thread_ts}`\n"
                    f"GitHub: {issue_url or github_request or github_error or 'not available'}\n"
                    f"Notion: {backlogger_notion or 'not available'}\n"
                    f"Plan: {grace_notion or 'not available'}\n"
                    f"Codex branch: `{codex_branch}`\n"
                    f"Transcript: `{self._container_path_to_local(str(transcript_path))}`"
                ),
            )
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            self._post_slash_response(
                response_url,
                f"*PropertyPeek smoke failed.*\n```{str(exc)[:1200]}```",
                thread_ts=command_thread_ts,
            )

    def _write_propertypeek_transcript(
        self,
        *,
        run_id: str,
        thread_ts: str,
        story_id: str,
        messages: list[tuple[str, str]],
        github: str,
        notion: str,
    ) -> str:
        transcript_path = self.settings.docs_root / f"propertypeek-transcript-{run_id}.md"
        lines = [
            f"# PropertyPeek Team Transcript - {run_id}",
            "",
            f"Story: {story_id}",
            f"Shared Slack thread: {thread_ts}",
            f"GitHub: {github or 'not available'}",
            f"Notion: {notion or 'not available'}",
            "",
            "## Team Conversation",
            "",
        ]
        for speaker, text in messages:
            lines.extend([f"### {speaker}", "", text, ""])
        transcript_path.write_text("\n".join(lines), encoding="utf-8")
        return str(transcript_path)

        def run_agent(text: str) -> tuple[str, dict[str, Any], list[dict[str, Any]]]:
            request = IncomingRequest(
                source="command",
                channel_id=form.get("channel_id", ""),
                user_id=form.get("user_id", "unknown"),
                text=text,
                thread_ts=thread_ts,
                command="/agent",
                raw_payload=form,
            )
            response = self.orchestrator.handle_request(request)
            task_id = self._task_id_from_response(response.get("text", ""))
            if not task_id:
                raise RuntimeError(f"Could not parse task id from agent response: {response}")
            actions = self._actions_for_task(task_id)
            return task_id, response, actions

        try:
            post(
                "Human",
                (
                    f"Starting `{project_name}` in channel `{form.get('channel_id', '')}`. "
                    "Goal: prove the agents collaborate visibly in Slack while writing to Notion and GitHub."
                ),
            )

            ticket_text = (
                f"ticket {project_name}: build a customer export approval workflow. "
                "Start from this Slack request, create a clean backlog item, write the card to Notion, "
                "queue a GitHub implementation issue, then hand context to Gemini, Claude, Grace, "
                "Codex, and Releaser. Acceptance criteria: Slack conversation is visible, GitHub issue "
                "exists, Notion cards exist, docs are written, and release approval is auditable."
            )
            backlogger_task, _, backlogger_actions = run_agent(ticket_text)
            backlogger_notion = self._payload_value(backlogger_actions, "create_notion_card", "page_url")
            github_request = self._payload_value(backlogger_actions, "create_issue", "request_path")
            github_live_issue = self._payload_value(backlogger_actions, "create_issue", "issue_url")
            post(
                "Backlogger",
                (
                    f"Created backlog task `{backlogger_task}`.\n"
                    f"Notion card: {backlogger_notion or 'not available'}\n"
                    f"GitHub issue: {github_live_issue or 'not available'}\n"
                    f"GitHub bridge request: `{github_request or 'not available'}`\n"
                    "Handoff: Gemini should compare architecture options; Claude should write the product memo."
                ),
            )

            issue_url = github_live_issue or self._wait_for_github_issue(backlogger_task, timeout_seconds=120)
            if issue_url:
                post("GitHub Bridge", f"Created issue: {issue_url}")

            gemini_text = (
                f"gemini review Backlogger task {backlogger_task} for {project_name}. "
                f"Use Notion card {backlogger_notion} and GitHub issue {issue_url or github_request}. "
                "Compare Slack intake, Notion sync, GitHub bridge, approval audit, and handover risks."
            )
            post("Backlogger -> Gemini", gemini_text)
            gemini_task, _, gemini_actions = run_agent(gemini_text)
            gemini_note = self._payload_value(gemini_actions, "write_analysis", "note_path")
            post(
                "Gemini",
                (
                    f"Completed tradeoff analysis in `{gemini_task}`.\n"
                    f"Analysis note: `{self._container_path_to_local(gemini_note)}`\n"
                    "Handoff: Claude should turn this into scope; Grace should turn scope into implementation steps."
                ),
            )

            claude_text = (
                f"claude use Backlogger task {backlogger_task} and Gemini note "
                f"{self._container_path_to_local(gemini_note)} for {project_name}. Draft product scope, "
                "agent responsibilities, acceptance criteria, risks, and M1 signoff expectations."
            )
            post("Gemini -> Claude", claude_text)
            claude_task, _, claude_actions = run_agent(claude_text)
            claude_note = self._payload_value(claude_actions, "write_product_memo", "note_path")
            post(
                "Claude",
                (
                    f"Drafted product memo in `{claude_task}`.\n"
                    f"Memo: `{self._container_path_to_local(claude_note)}`\n"
                    "Handoff: Grace should plan the implementation and prepare PR metadata."
                ),
            )

            grace_text = (
                f"plan feature for {project_name}. Use Backlogger task {backlogger_task}, "
                f"Notion card {backlogger_notion}, GitHub issue {issue_url or github_request}, "
                f"Gemini note {self._container_path_to_local(gemini_note)}, and Claude memo "
                f"{self._container_path_to_local(claude_note)}. Include acceptance criteria, backlog visibility, "
                "and PR preparation notes."
            )
            post("Claude -> Grace", grace_text)
            grace_task, _, grace_actions = run_agent(grace_text)
            grace_notion = self._payload_value(grace_actions, "create_notion_card", "page_url")
            grace_branch = self._payload_value(grace_actions, "prepare_pull_request", "branch_name")
            post(
                "Grace",
                (
                    f"Planned implementation in `{grace_task}`.\n"
                    f"Plan card: {grace_notion or 'not available'}\n"
                    f"PR branch proposal: `{grace_branch or 'not available'}`\n"
                    "Handoff: Codex should prepare the implementation handoff."
                ),
            )

            codex_text = (
                f"codex implement {project_name}. Use GitHub issue {issue_url or github_request}, "
                f"Backlogger card {backlogger_notion}, Grace plan card {grace_notion}, "
                f"Gemini analysis {self._container_path_to_local(gemini_note)}, and Claude memo "
                f"{self._container_path_to_local(claude_note)}. Prepare implementation steps, tests, "
                "PR title, rollout notes, and hand to Releaser."
            )
            post("Grace -> Codex", codex_text)
            codex_task, _, codex_actions = run_agent(codex_text)
            codex_branch = self._payload_value(codex_actions, "prepare_pull_request", "branch_name")
            post(
                "Codex",
                (
                    f"Prepared implementation handoff in `{codex_task}`.\n"
                    f"Branch proposal: `{codex_branch or 'not available'}`\n"
                    "Handoff: Releaser should prepare changelog and request approval."
                ),
            )

            release_text = (
                f"release {project_name}. Use Codex branch {codex_branch}, Grace branch {grace_branch}, "
                f"GitHub issue {issue_url or github_request}, Notion cards {backlogger_notion} and "
                f"{grace_notion}, Gemini note {self._container_path_to_local(gemini_note)}, and Claude memo "
                f"{self._container_path_to_local(claude_note)}. Prepare release notes and request deployment approval."
            )
            post("Codex -> Releaser", release_text)
            release_task, _, release_actions = run_agent(release_text)
            approval_action = next(
                (action for action in release_actions if action.get("requires_approval")),
                None,
            )
            post(
                "Releaser",
                (
                    f"Prepared release task `{release_task}`.\n"
                    f"Approval required: `{bool(approval_action)}`"
                ),
            )

            approval = next(
                (
                    approval
                    for approval in self.storage.list_approvals(limit=20)
                    if approval.task_id == release_task
                    and approval.status == ApprovalStatus.PENDING
                ),
                None,
            )
            if approval:
                decision = self.orchestrator.handle_interaction(
                    {
                        "user": {"id": form.get("user_id", "unknown")},
                        "actions": [
                            {
                                "action_id": "approve_action",
                                "value": json.dumps(
                                    {
                                        "approval_id": approval.approval_id,
                                        "task_id": release_task,
                                    }
                                ),
                            }
                        ],
                    }
                )
                post("Human Approver", decision.get("text", "Approval completed."))

            post(
                "Smoke Result",
                (
                    "End-to-end live Slack team smoke completed.\n"
                    f"Thread id: `{thread_ts}`\n"
                    f"GitHub: {issue_url or github_request}\n"
                    f"Notion: {backlogger_notion}\n"
                    f"Plan: {grace_notion}\n"
                    f"Codex branch: `{codex_branch}`"
                ),
            )
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            self._post_slash_response(
                response_url,
                f"*Slack Agent Team smoke failed.*\n```{str(exc)[:1200]}```",
                thread_ts=command_thread_ts,
            )

    def _post_slash_response(
        self,
        response_url: str,
        text: str,
        *,
        thread_ts: str | None = None,
    ) -> None:
        payload: dict[str, Any] = {
            "response_type": "in_channel",
            "text": text,
        }
        if thread_ts:
            payload["thread_ts"] = thread_ts
        with httpx.Client(timeout=15.0) as client:
            response = client.post(response_url, json=payload)
            response.raise_for_status()

    def _task_id_from_response(self, text: str) -> str | None:
        match = re.search(r"`(task_[a-f0-9]+)`", text)
        return match.group(1) if match else None

    def _actions_for_task(self, task_id: str) -> list[dict[str, Any]]:
        events = [
            event
            for event in self.storage.list_audit_events(task_id=task_id)
            if event["action"] == "complete_task"
        ]
        if not events:
            return []
        return list(events[-1]["details"].get("actions", []))

    def _payload_value(
        self,
        actions: list[dict[str, Any]],
        action_type: str,
        key: str,
    ) -> str | None:
        for action in actions:
            if action.get("action_type") == action_type:
                value = action.get("payload", {}).get(key)
                return str(value) if value else None
        return None

    def _container_path_to_local(self, path: str | None) -> str:
        if not path:
            return "not available"
        return path.replace("/app/", "./")

    def _wait_for_github_issue(
        self,
        task_id: str,
        *,
        timeout_seconds: int,
    ) -> str | None:
        if not self.settings.github_repo:
            return None
        deadline = time.time() + timeout_seconds
        query = f'repo:{self.settings.github_repo} is:issue "Slack-Agent-Task: {task_id}"'
        while time.time() < deadline:
            try:
                with httpx.Client(timeout=20.0) as client:
                    response = client.get(
                        "https://api.github.com/search/issues",
                        headers={
                            "Accept": "application/vnd.github+json",
                            "User-Agent": "slack-agent-team-live-smoke",
                        },
                        params={"q": query},
                    )
                    response.raise_for_status()
                    items = response.json().get("items", [])
                    if items:
                        return str(items[0].get("html_url"))
            except httpx.HTTPError:
                pass
            time.sleep(10)
        return None

    def _json_response(
        self,
        start_response: Callable[[str, list[tuple[str, str]]], None],
        status: HTTPStatus,
        payload: dict[str, Any],
    ) -> list[bytes]:
        body = json.dumps(payload, default=str).encode("utf-8")
        start_response(
            f"{status.value} {status.phrase}",
            [
                ("Content-Type", "application/json; charset=utf-8"),
                ("Content-Length", str(len(body))),
            ],
        )
        return [body]

    def _html_response(
        self,
        start_response: Callable[[str, list[tuple[str, str]]], None],
        status: HTTPStatus,
        body: str,
    ) -> list[bytes]:
        encoded = body.encode("utf-8")
        start_response(
            f"{status.value} {status.phrase}",
            [
                ("Content-Type", "text/html; charset=utf-8"),
                ("Content-Length", str(len(encoded))),
            ],
        )
        return [encoded]

    def _render_dashboard(self) -> str:
        tasks = self.storage.list_tasks(limit=10)
        work_items = self.storage.list_work_items(limit=50)
        approvals = self.storage.list_approvals(limit=10)
        pending_approvals = self.storage.list_approvals(
            limit=10,
            status=ApprovalStatus.PENDING,
        )
        board_columns = []
        for status in WorkItemStatus:
            cards = [
                item
                for item in work_items
                if item.status == status
            ][:8]
            card_html = "".join(
                (
                    "<article class='card'>"
                    f"<strong>{escape(item.title)}</strong>"
                    f"<small>{escape(item.work_item_id)} &middot; confidence {item.confidence_score}%</small>"
                    "</article>"
                )
                for item in cards
            ) or "<p class='empty'>No cards.</p>"
            board_columns.append(
                "<div class='board-column'>"
                f"<h3>{escape(status.value.title())}</h3>"
                f"{card_html}"
                "</div>"
            )
        board_html = "".join(board_columns)
        agent_cards = "".join(
            (
                "<div class='agent-card'>"
                f"<strong>{escape(profile['display_name'])}</strong>"
                f"<span>{escape(profile['mission'])}</span>"
                "</div>"
            )
            for profile in AGENT_PROFILES.values()
        )
        integration_cards = "".join(
            (
                f"<article class='integration-card integration-{escape(status['status'])}'>"
                f"<strong>{escape(status['name'])}</strong>"
                f"<span>{escape(status['status'].replace('_', ' ').title())}</span>"
                f"<small>{escape(status['summary'])}</small>"
                "</article>"
            )
            for status in self._integration_statuses()
        )
        task_rows = "".join(
            (
                "<tr>"
                f"<td>{escape(task.task_id)}</td>"
                f"<td>{escape(task.assigned_agent)}</td>"
                f"<td>{escape(str(task.status))}</td>"
                f"<td>{escape(str(task.risk_level))}</td>"
                f"<td>{escape(task.created_at)}</td>"
                "</tr>"
            )
            for task in tasks
        ) or "<tr><td colspan='5'>No tasks yet.</td></tr>"
        approval_rows = "".join(
            (
                "<tr>"
                f"<td>{escape(approval.approval_id)}</td>"
                f"<td>{escape(approval.task_id)}</td>"
                f"<td>{escape(approval.requested_action)}</td>"
                f"<td>{escape(str(approval.status))}</td>"
                f"<td>{escape(approval.created_at)}</td>"
                "</tr>"
            )
            for approval in approvals
        ) or "<tr><td colspan='5'>No approvals yet.</td></tr>"
        base_url = self.settings.public_base_url or f"http://{self.settings.app_host}:{self.settings.app_port}"
        return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(self.settings.app_name)}</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f7f6f2;
      --panel: #ffffff;
      --ink: #1d1d1b;
      --accent: #0d6b5d;
      --border: #d8d1c5;
      --muted: #5a5a52;
    }}
    body {{
      margin: 0;
      font-family: "Segoe UI", Arial, sans-serif;
      background: linear-gradient(135deg, #efe7d8, var(--bg));
      color: var(--ink);
    }}
    main {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 32px 20px 56px;
    }}
    .hero {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 24px;
      box-shadow: 0 14px 40px rgba(0, 0, 0, 0.08);
    }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
      margin-top: 18px;
    }}
    .stat, .panel {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 18px;
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.05);
    }}
    .panels {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 16px;
      margin-top: 18px;
    }}
    .agent-grid, .board {{
      display: grid;
      gap: 12px;
      margin-top: 18px;
    }}
    .integration-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
      margin-top: 18px;
    }}
    .agent-grid {{
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    }}
    .board {{
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    }}
    .agent-card, .board-column {{
      background: #fbfaf7;
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 14px;
    }}
    .integration-card {{
      background: #fbfaf7;
      border: 1px solid var(--border);
      border-left: 4px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      min-height: 96px;
    }}
    .integration-card span {{
      display: block;
      margin-top: 6px;
      font-size: 13px;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--muted);
    }}
    .integration-card small {{
      display: block;
      margin-top: 8px;
      color: var(--muted);
      line-height: 1.35;
    }}
    .integration-ready {{
      border-left-color: #0d6b5d;
    }}
    .integration-configured {{
      border-left-color: #1b5f9e;
    }}
    .integration-dry_run {{
      border-left-color: #a45f00;
    }}
    .integration-disabled {{
      border-left-color: #8b8b83;
    }}
    .agent-card span, .card small {{
      display: block;
      margin-top: 6px;
      color: var(--muted);
      line-height: 1.35;
    }}
    .board-column h3 {{
      margin: 0 0 10px;
    }}
    .card {{
      background: #fffefb;
      border: 1px solid #e8dfd1;
      border-radius: 12px;
      margin: 8px 0;
      padding: 10px;
    }}
    .empty {{
      margin: 0;
      font-size: 14px;
    }}
    h1, h2 {{
      margin: 0 0 10px;
    }}
    .eyebrow {{
      color: var(--accent);
      text-transform: uppercase;
      letter-spacing: 0.08em;
      font-size: 12px;
      font-weight: 700;
    }}
    p, li {{
      color: var(--muted);
      line-height: 1.5;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    th, td {{
      padding: 10px 8px;
      text-align: left;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
    }}
    th {{
      color: var(--muted);
      font-weight: 600;
    }}
    code {{
      background: #f1eee8;
      border-radius: 6px;
      padding: 2px 6px;
    }}
    a {{
      color: var(--accent);
    }}
  </style>
</head>
<body>
  <main>
    <section class="hero">
      <div class="eyebrow">Operator Dashboard</div>
      <h1>{escape(self.settings.app_name)}</h1>
      <p>Slack-based AI agent team control surface. This service receives Slack events and commands, routes requests to specialist agents, records audit events, and pauses high-risk actions for approval.</p>
      <div class="stats">
        <div class="stat"><strong>{len(tasks)}</strong><br>Recent tasks</div>
        <div class="stat"><strong>{len(work_items)}</strong><br>Board cards</div>
        <div class="stat"><strong>{len(approvals)}</strong><br>Recent approvals</div>
        <div class="stat"><strong>{len(pending_approvals)}</strong><br>Pending approvals</div>
        <div class="stat"><strong>{escape(base_url)}</strong><br>Base URL</div>
      </div>
    </section>
    <section class="panel" style="margin-top: 18px;">
      <h2>Agent Team</h2>
      <p>Implements the Slack/GitHub/Notion loop: humans bring messy work through Slack, GitHub, and the backlog board; agents turn it into scoped cards, code plans, release notes, and approvals.</p>
      <div class="agent-grid">{agent_cards}</div>
    </section>
    <section class="panel" style="margin-top: 18px;">
      <h2>Integration Readiness</h2>
      <p>Runtime configuration status. Secret values are never displayed; dry-run services still produce local audit records and proposals.</p>
      <div class="integration-grid">{integration_cards}</div>
    </section>
    <section class="panel" style="margin-top: 18px;">
      <h2>Backlog Board</h2>
      <p>Local Notion-style board. Configure <code>NOTION_TOKEN</code> and <code>NOTION_DATABASE_ID</code> to mirror Backlogger cards into Notion.</p>
      <div class="board">{board_html}</div>
    </section>
    <section class="panels">
      <div class="panel">
        <h2>Endpoints</h2>
        <ul>
          <li><code>GET /healthz</code></li>
          <li><code>GET /tasks</code></li>
          <li><code>GET /approvals</code></li>
          <li><code>GET /board</code></li>
          <li><code>GET /audit</code></li>
          <li><code>GET /integrations</code></li>
          <li><code>POST /slack/events</code></li>
          <li><code>POST /slack/commands</code></li>
          <li><code>POST /slack/interactions</code></li>
        </ul>
      </div>
      <div class="panel">
        <h2>Slack wiring</h2>
        <p>Import the provided manifest and point it at this service. For local testing, use a tunnel and set <code>PUBLIC_BASE_URL</code> to the externally reachable HTTPS URL.</p>
        <p>Approval actions post into <code>{escape(self.settings.slack_approval_channel)}</code>.</p>
      </div>
    </section>
    <section class="panels">
      <div class="panel">
        <h2>Recent Tasks</h2>
        <table>
          <thead><tr><th>ID</th><th>Agent</th><th>Status</th><th>Risk</th><th>Created</th></tr></thead>
          <tbody>{task_rows}</tbody>
        </table>
      </div>
      <div class="panel">
        <h2>Recent Approvals</h2>
        <table>
          <thead><tr><th>ID</th><th>Task</th><th>Action</th><th>Status</th><th>Created</th></tr></thead>
          <tbody>{approval_rows}</tbody>
        </table>
      </div>
    </section>
  </main>
</body>
</html>"""

    def _integration_statuses(self) -> list[dict[str, str]]:
        github_repo_ready = bool(
            self.settings.github_repo and self.settings.github_repo != "owner/repo"
        )
        github_ready = bool(
            self.settings.github_issues_enabled
            and self.settings.github_token
            and github_repo_ready
        )
        github_bridge_ready = bool(
            self.settings.github_issues_enabled
            and self.settings.github_issue_bridge_enabled
            and self.settings.github_ssh_repo
            and self.settings.github_ssh_key_path
            and self.settings.github_ssh_key_path.exists()
            and github_repo_ready
        )
        notion_ready = bool(
            self.settings.notion_token and self.settings.notion_database_id
        )
        slack_ready = bool(
            self.settings.slack_signing_secret and self.settings.slack_bot_token
        )
        return [
            {
                "id": "slack",
                "name": "Slack",
                "status": "ready" if slack_ready else "dry_run",
                "summary": (
                    "Signing secret and bot token are configured."
                    if slack_ready
                    else "Missing signing secret or bot token."
                ),
            },
            {
                "id": "codex",
                "name": "Codex",
                "status": "ready",
                "summary": "Codex-operated control plane; OPENAI_API_KEY is optional and not required.",
            },
            {
                "id": "github",
                "name": "GitHub Issues",
                "status": (
                    "ready"
                    if github_ready or github_bridge_ready
                    else "disabled"
                    if not self.settings.github_issues_enabled
                    else "dry_run"
                ),
                "summary": (
                    f"Issues will be created in {self.settings.github_repo}."
                    if github_ready
                    else f"Issues will be queued over SSH into {self.settings.github_repo}."
                    if github_bridge_ready
                    else (
                        f"Repo target is {self.settings.github_repo}; issue creation stays dry-run until a token is configured."
                        if github_repo_ready
                        else "Issue proposals are stored locally until token and repo are configured."
                    )
                ),
            },
            {
                "id": "notion",
                "name": "Notion",
                "status": "ready" if notion_ready else "dry_run",
                "summary": (
                    "Backlog cards will be mirrored into the configured Notion database."
                    if notion_ready
                    else (
                        "Database target is configured; backlog cards stay local until a token is configured."
                        if self.settings.notion_database_id
                        else "Backlog cards stay on the local board until token and database are configured."
                    )
                ),
            },
        ]


def create_app(settings: Settings | None = None) -> SlackAgentTeamApp:
    if settings is None:
        from pathlib import Path

        settings = Settings.from_env(Path(__file__).resolve().parents[2])
    return SlackAgentTeamApp(settings)


def _is_url_verification(body: bytes) -> bool:
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return False
    return payload.get("type") == "url_verification" and "challenge" in payload
