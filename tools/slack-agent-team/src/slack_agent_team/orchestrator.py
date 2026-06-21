from __future__ import annotations

import json
import re
from dataclasses import asdict
from typing import Any

from .agents import AgentRegistry, heuristic_risk
from .llm import OpenAIReasoner
from .schemas import (
    AgentAction,
    AgentResult,
    ApprovalStatus,
    IncomingRequest,
    RiskLevel,
    RouteDecision,
    TaskRecord,
    TaskStatus,
)
from .settings import Settings
from .slack_support import SlackApiClient, approval_blocks
from .storage import Storage


COMMAND_TO_AGENT = {
    "/agent": None,
    "/agent-plan": "grace",
    "/agent-create-ticket": "backlogger",
    "/agent-review-pr": "cursor",
    "/agent-release-summary": "releaser",
    "/agent-risk-check": "governance",
}


def _contains_route_keyword(text: str, keyword: str) -> bool:
    if len(keyword) <= 3 and keyword.replace("_", "").isalnum():
        return re.search(rf"\b{re.escape(keyword)}\b", text) is not None
    return keyword in text

GENERIC_AGENT_KEYWORDS = {
    "grace": "grace",
    "plan": "grace",
    "planner": "grace",
    "feature": "grace",
    "build": "grace",
    "cursor": "cursor",
    "codex": "codex",
    "gemini": "gemini",
    "claude": "claude",
    "code": "cursor",
    "implement": "cursor",
    "review": "cursor",
    "pr": "cursor",
    "ticket": "backlogger",
    "backlog": "backlogger",
    "backlogger": "backlogger",
    "story": "backlogger",
    "triage": "backlogger",
    "thread": "backlogger",
    "release": "releaser",
    "releaser": "releaser",
    "ship": "releaser",
    "changelog": "releaser",
    "risk": "governance",
    "governance": "governance",
    "docs": "releaser",
    "document": "releaser",
    "documentation": "releaser",
}


class RequestRouter:
    def __init__(self, reasoner: OpenAIReasoner) -> None:
        self.reasoner = reasoner

    def route(self, request: IncomingRequest) -> RouteDecision:
        if request.command == "/agent":
            token = request.text.strip().split(" ", 1)[0].lower() if request.text.strip() else ""
            mapped = GENERIC_AGENT_KEYWORDS.get(token)
            if mapped:
                return RouteDecision(
                    agent_name=mapped,
                    confidence=0.9,
                    rationale=f"Mapped from generic /agent command keyword `{token}`.",
                )
        if request.command and request.command in COMMAND_TO_AGENT and COMMAND_TO_AGENT[request.command]:
            return RouteDecision(
                agent_name=COMMAND_TO_AGENT[request.command],
                confidence=1.0,
                rationale=f"Mapped directly from slash command {request.command}.",
            )

        llm_decision = self.reasoner.route_request(request.text) if self.reasoner.enabled else None
        if llm_decision:
            return llm_decision

        lower = request.text.lower()
        rules = [
            ("releaser", ["release", "deploy", "ship", "changelog"]),
            ("governance", ["risk", "policy", "privacy", "sensitive", "pii", "approval"]),
            ("codex", ["codex"]),
            ("gemini", ["gemini"]),
            ("claude", ["claude"]),
            ("cursor", ["code", "review", "pr", "branch", "pull request", "test coverage"]),
            ("backlogger", ["ticket", "backlog", "story", "duplicate", "prioritise", "thread"]),
            ("grace", ["plan", "requirements", "ambiguity", "scope", "spec", "feature", "implement"]),
        ]
        for agent_name, keywords in rules:
            if any(_contains_route_keyword(lower, keyword) for keyword in keywords):
                return RouteDecision(
                    agent_name=agent_name,
                    confidence=0.7,
                    rationale=f"Heuristic keyword match for {agent_name}.",
                )
        return RouteDecision(
            agent_name="backlogger",
            confidence=0.45,
            rationale="Defaulted to Backlogger for an unclassified request.",
        )


class Orchestrator:
    def __init__(
        self,
        *,
        settings: Settings,
        storage: Storage,
        slack_client: SlackApiClient,
    ) -> None:
        self.settings = settings
        self.storage = storage
        self.slack_client = slack_client
        self.reasoner = OpenAIReasoner(settings)
        self.router = RequestRouter(self.reasoner)
        self.agents = AgentRegistry(
            reasoner=self.reasoner,
            backlog_tool=__import__(
                "slack_agent_team.tooling", fromlist=["LocalBacklogTool"]
            ).LocalBacklogTool(storage),
            github_tool=__import__(
                "slack_agent_team.tooling", fromlist=["GitHubTool"]
            ).GitHubTool(settings),
            docs_tool=__import__(
                "slack_agent_team.tooling", fromlist=["DocsTool"]
            ).DocsTool(settings),
            notion_tool=__import__(
                "slack_agent_team.tooling", fromlist=["NotionTool"]
            ).NotionTool(settings),
        )

    def handle_request(self, request: IncomingRequest) -> dict[str, Any]:
        normalized_text = request.text.strip().lower()
        if request.command == "/agent-status" or (
            request.command == "/agent" and normalized_text.startswith("status")
        ):
            return self._status_response()
        if request.command == "/agent-stop" or (
            request.command == "/agent" and normalized_text.startswith("stop")
        ):
            return self._stop_latest_task(request)

        initial_risk = heuristic_risk(request.text)
        contains_sensitive_data = bool(initial_risk.get("sensitive_data"))
        stored_source_text = (
            redact_pii_text(request.text) if contains_sensitive_data else request.text
        )
        routed_request = (
            IncomingRequest(
                source=request.source,
                channel_id=request.channel_id,
                user_id=request.user_id,
                text=stored_source_text,
                thread_ts=request.thread_ts,
                command=request.command,
                raw_payload=request.raw_payload,
            )
            if contains_sensitive_data
            else request
        )
        route = (
            RouteDecision(
                agent_name="governance",
                confidence=1.0,
                rationale="Forced to Governance because potential PII or sensitive data was detected.",
            )
            if contains_sensitive_data
            else self.router.route(request)
        )
        task = self.storage.create_task(
            channel_id=request.channel_id,
            requested_by=request.user_id,
            source_text=request.text,
            thread_ts=request.thread_ts,
            assigned_agent=route.agent_name,
            status=TaskStatus.IN_PROGRESS,
            risk_level=RiskLevel(str(initial_risk["risk_level"])),
            metadata={
                "source": request.source,
                "route_confidence": route.confidence,
                "route_rationale": route.rationale,
                "command": request.command,
            },
        )
        self.storage.log_event(
            task_id=task.task_id,
            actor_type="orchestrator",
            actor_name="orchestrator",
            action="route_request",
            details=asdict(route),
        )

        result = self.agents.run(route.agent_name, routed_request, task)
        updated_task = self.storage.update_task(
            task.task_id,
            assigned_agent=result.agent_name,
            status=result.status,
            risk_level=result.risk_level,
            metadata={**task.metadata, "result": result.details},
        )
        self.storage.log_event(
            task_id=task.task_id,
            actor_type="agent",
            actor_name=result.agent_name,
            action="complete_task",
            details={
                "summary": result.summary,
                "status": result.status,
                "risk_level": result.risk_level,
                "actions": [asdict(action) for action in result.actions],
            },
        )

        approvals = self._create_approvals_if_needed(updated_task, request, result)
        response = self._compose_slack_response(updated_task, route, result, approvals)

        if request.source == "event":
            self.slack_client.post_message(
                channel=request.channel_id,
                text=response["text"],
                thread_ts=request.thread_ts,
                blocks=response.get("blocks"),
            )

        return response

    def handle_interaction(self, payload: dict[str, Any]) -> dict[str, Any]:
        actions = payload.get("actions", [])
        if not actions:
            return {"text": "No interactive action received.", "response_type": "ephemeral"}
        action = actions[0]
        action_id = action.get("action_id", "")
        value = json.loads(action.get("value", "{}"))
        approval_id = value["approval_id"]
        actor = payload.get("user", {}).get("id", "unknown")
        new_status = (
            ApprovalStatus.APPROVED
            if action_id == "approve_action"
            else ApprovalStatus.REJECTED
        )
        approval = self.storage.update_approval(approval_id, new_status, actor)
        task_status = (
            TaskStatus.COMPLETED
            if new_status == ApprovalStatus.APPROVED
            else TaskStatus.CANCELLED
        )
        self.storage.update_task(approval.task_id, status=task_status)
        self.storage.log_event(
            task_id=approval.task_id,
            actor_type="human",
            actor_name=actor,
            action="approval_decision",
            details={"approval_id": approval_id, "status": new_status},
        )
        text = (
            f"Approval `{approval.approval_id}` approved by <@{actor}>."
            if new_status == ApprovalStatus.APPROVED
            else f"Approval `{approval.approval_id}` rejected by <@{actor}>."
        )
        return {"text": text, "replace_original": True}

    def _create_approvals_if_needed(
        self, task: TaskRecord, request: IncomingRequest, result: AgentResult
    ) -> list[dict[str, Any]]:
        approval_payloads: list[dict[str, Any]] = []
        for action in result.actions:
            if not action.requires_approval or not action.approval_action:
                continue
            approval = self.storage.create_approval(
                task_id=task.task_id,
                requested_action=action.approval_action,
                requested_by=request.user_id,
                channel_id=request.channel_id,
                details=action.payload,
            )
            self.storage.log_event(
                task_id=task.task_id,
                actor_type="orchestrator",
                actor_name="approval_manager",
                action="request_approval",
                details={"approval_id": approval.approval_id, "action": action.approval_action},
            )
            blocks = approval_blocks(approval, action.summary)
            self.slack_client.post_message(
                channel=self.settings.slack_approval_channel,
                text=f"Approval required for {task.task_id}: {action.summary}",
                blocks=blocks,
            )
            approval_payloads.append({"approval": approval, "action": action})
        return approval_payloads

    def _compose_slack_response(
        self,
        task: TaskRecord,
        route: RouteDecision,
        result: AgentResult,
        approvals: list[dict[str, Any]],
    ) -> dict[str, Any]:
        lines = [
            f"*Task:* `{task.task_id}`",
            f"*Agent:* `{result.agent_name}`",
            f"*Status:* `{result.status}`",
            f"*Risk:* `{result.risk_level}`",
            f"*Route rationale:* {route.rationale}",
            "",
            result.summary,
        ]
        if result.follow_up_questions:
            lines.extend(["", "*Questions:*"])
            lines.extend(f"- {question}" for question in result.follow_up_questions)
        if approvals:
            lines.extend(
                [
                    "",
                    f"*Approvals requested:* {len(approvals)}",
                    f"See {self.settings.slack_approval_channel} for action buttons.",
                ]
            )
        return {
            "response_type": "ephemeral",
            "text": "\n".join(lines),
        }

    def _status_response(self) -> dict[str, Any]:
        tasks = self.storage.list_tasks(limit=10)
        if not tasks:
            return {"response_type": "ephemeral", "text": "No tasks recorded yet."}
        lines = ["Recent tasks:"]
        for task in tasks:
            lines.append(
                f"- `{task.task_id}` | agent=`{task.assigned_agent}` | status=`{task.status}` | risk=`{task.risk_level}`"
            )
        return {"response_type": "ephemeral", "text": "\n".join(lines)}

    def _stop_latest_task(self, request: IncomingRequest) -> dict[str, Any]:
        tasks = self.storage.list_tasks(limit=10)
        if not tasks:
            return {"response_type": "ephemeral", "text": "No active tasks to stop."}
        latest = tasks[0]
        self.storage.update_task(latest.task_id, status=TaskStatus.CANCELLED)
        self.storage.log_event(
            task_id=latest.task_id,
            actor_type="human",
            actor_name=request.user_id,
            action="cancel_task",
            details={"source": request.source},
        )
        return {
            "response_type": "ephemeral",
            "text": f"Cancelled latest task `{latest.task_id}`.",
        }
