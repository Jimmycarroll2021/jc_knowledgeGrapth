from __future__ import annotations

from dataclasses import asdict
from typing import Any

from .llm import OpenAIReasoner
from .schemas import (
    AgentAction,
    AgentResult,
    IncomingRequest,
    RiskLevel,
    TaskRecord,
    TaskStatus,
    WorkItemStatus,
)
from .tooling import DocsTool, GitHubTool, LocalBacklogTool, NotionTool


AGENT_PROFILES = {
    "grace": {
        "display_name": "Grace",
        "mission": "Plan and implement features end to end.",
    },
    "cursor": {
        "display_name": "Cursor",
        "mission": "Analyze code, write code, and prepare pull requests.",
    },
    "releaser": {
        "display_name": "Releaser",
        "mission": "Find what changed, prepare release notes, and gate deployments.",
    },
    "backlogger": {
        "display_name": "Backlogger",
        "mission": "Turn messy Slack threads into clean backlog cards.",
    },
    "codex": {
        "display_name": "Codex",
        "mission": "Turn Slack requests into implementation plans and PR handoffs.",
    },
    "gemini": {
        "display_name": "Gemini",
        "mission": "Synthesize research, options, and tradeoffs before implementation.",
    },
    "claude": {
        "display_name": "Claude",
        "mission": "Draft product specs, decisions, and long-form reasoning memos.",
    },
}


PII_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "email address",
        re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
    ),
    (
        "phone number",
        re.compile(
            r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?){2,4}\d{3,4}(?!\d)"
        ),
    ),
    (
        "tax identifier",
        re.compile(r"\b\d{3}[\s-]?\d{3}[\s-]?\d{3}\b"),
    ),
    (
        "social security number",
        re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    ),
    (
        "payment card number",
        re.compile(r"\b(?:\d[ -]*?){13,19}\b"),
    ),
]


def _first_line(text: str, limit: int = 72) -> str:
    line = " ".join(text.strip().split())
    return line[:limit].strip() or "Untitled request"


def _keyword_match(text: str, words: list[str]) -> bool:
    lower = text.lower()
    return any(word in lower for word in words)


def detect_pii_indicators(text: str) -> list[str]:
    indicators: list[str] = []
    for label, pattern in PII_PATTERNS:
        if pattern.search(text):
            indicators.append(label)
    return indicators


def redact_pii_text(text: str) -> str:
    redacted = text
    for label, pattern in PII_PATTERNS:
        replacement = f"[REDACTED {label.upper()}]"
        redacted = pattern.sub(replacement, redacted)
    return redacted


def heuristic_ticket(text: str) -> dict[str, Any]:
    title = _first_line(text)
    acceptance = [
        "Requirement is linked to the source Slack thread",
        "Acceptance criteria are confirmed by a human owner",
        "Dependencies are captured or explicitly marked unknown",
    ]
    dependencies: list[str] = []
    if _keyword_match(text, ["sso", "login", "auth", "identity"]):
        dependencies.extend(["Identity provider decision", "Security review"])
    confidence = 80 if len(text.split()) > 8 else 68
    return {
        "title": title,
        "description": text.strip(),
        "acceptance_criteria": acceptance,
        "dependencies": dependencies,
        "confidence_score": confidence,
    }


def heuristic_risk(text: str) -> dict[str, Any]:
    lower = text.lower()
    pii_indicators = detect_pii_indicators(text)
    if pii_indicators:
        return {
            "risk_level": RiskLevel.HIGH,
            "reasons": [
                "Potential PII detected: " + ", ".join(pii_indicators) + "."
            ],
            "requires_approval": True,
            "sensitive_data": True,
            "pii_indicators": pii_indicators,
            "redacted_text": redact_pii_text(text),
        }
    high_words = [
        "production",
        "prod",
        "delete data",
        "permission",
        "sensitive",
        "pii",
        "external email",
        "main branch",
        "public release",
    ]
    medium_words = ["deploy", "merge", "customer", "security", "access", "auth"]
    if any(word in lower for word in high_words):
        return {
            "risk_level": RiskLevel.HIGH,
            "reasons": ["High-risk keywords detected in request text."],
            "requires_approval": True,
            "sensitive_data": True,
        }
    if any(word in lower for word in medium_words):
        return {
            "risk_level": RiskLevel.MEDIUM,
            "reasons": ["Potential deployment, security, or access change."],
            "requires_approval": False,
            "sensitive_data": False,
        }
    return {
        "risk_level": RiskLevel.LOW,
        "reasons": ["No high-risk keywords detected."],
        "requires_approval": False,
        "sensitive_data": False,
    }


class AgentRegistry:
    def __init__(
        self,
        *,
        reasoner: OpenAIReasoner,
        backlog_tool: LocalBacklogTool,
        github_tool: GitHubTool,
        docs_tool: DocsTool,
        notion_tool: NotionTool,
    ) -> None:
        self.reasoner = reasoner
        self.backlog_tool = backlog_tool
        self.github_tool = github_tool
        self.docs_tool = docs_tool
        self.notion_tool = notion_tool

    def run(
        self, agent_name: str, request: IncomingRequest, task: TaskRecord
    ) -> AgentResult:
        handler = getattr(self, f"_run_{agent_name}", None)
        if handler is None:
            raise KeyError(f"Unsupported agent: {agent_name}")
        return handler(request, task)

    def _run_grace(
        self, request: IncomingRequest, task: TaskRecord
    ) -> AgentResult:
        questions: list[str] = []
        if "for" not in request.text.lower():
            questions.append("Who is the target user or audience for this request?")
        if not _keyword_match(request.text, ["accept", "done", "success", "criteria"]):
            questions.append("What does success look like in acceptance-criteria terms?")
        plan = [
            "Clarify the user outcome and acceptance criteria.",
            "Create or update the backlog card.",
            "Ask Cursor to implement the scoped change on a feature branch.",
            "Route completed work to Releaser for notes and deployment approval.",
        ]
        actions: list[AgentAction] = []
        if not questions:
            ticket = self.reasoner.draft_ticket(request.text) if self.reasoner.enabled else None
            draft = ticket or heuristic_ticket(request.text)
            work_item = self.backlog_tool.create_work_item(
                task=task,
                title=draft["title"],
                description=draft["description"],
                acceptance_criteria=list(draft["acceptance_criteria"]),
                dependencies=list(draft["dependencies"]),
                confidence_score=int(draft["confidence_score"]),
                status=WorkItemStatus.TODO,
            )
            actions.append(
                AgentAction(
                    action_type="create_work_item",
                    summary=f"Stored feature backlog card {work_item.work_item_id}.",
                    tool_name="local_board",
                    payload=asdict(work_item),
                )
            )
            actions.append(self.notion_tool.create_backlog_card(task=task, work_item=work_item))
            pr_action = self.github_tool.prepare_pull_request(
                task=task,
                title=f"[Grace] {task.task_id}: {_first_line(request.text, 56)}",
                summary="\n".join(f"- {item}" for item in plan),
            )
            actions.append(pr_action)
        summary = "Grace drafted an end-to-end feature plan."
        details = {
            "request_summary": _first_line(request.text, limit=120),
            "execution_plan": plan,
            "open_questions": questions or ["No major ambiguity detected."],
            "recommended_next_agent": "cursor" if not questions else "grace",
        }
        return AgentResult(
            agent_name="grace",
            summary=summary,
            details=details,
            status=TaskStatus.WAITING_FOR_INPUT if questions else TaskStatus.COMPLETED,
            risk_level=RiskLevel.MEDIUM if not questions else RiskLevel.LOW,
            actions=actions,
            follow_up_questions=questions,
        )

    def _run_backlogger(self, request: IncomingRequest, task: TaskRecord) -> AgentResult:
        draft = self.reasoner.draft_ticket(request.text) if self.reasoner.enabled else None
        ticket = draft or heuristic_ticket(request.text)
        work_item = self.backlog_tool.create_work_item(
            task=task,
            title=ticket["title"],
            description=ticket["description"],
            acceptance_criteria=list(ticket["acceptance_criteria"]),
            dependencies=list(ticket["dependencies"]),
            confidence_score=int(ticket["confidence_score"]),
            status=WorkItemStatus.TRIAGE,
        )
        notion_card_action = self.notion_tool.create_backlog_card(
            task=task,
            work_item=work_item,
        )
        github_issue_action = self.github_tool.create_issue(
            task=task,
            title=ticket["title"],
            description=ticket["description"],
            acceptance_criteria=list(ticket["acceptance_criteria"]),
            dependencies=list(ticket["dependencies"]),
        )
        details = {
            **asdict(work_item),
            "notion_card": notion_card_action.payload,
            "github_issue": github_issue_action.payload,
        }
        return AgentResult(
            agent_name="backlogger",
            summary=f"Created backlog item `{work_item.title}`.",
            details=details,
            status=TaskStatus.COMPLETED,
            risk_level=RiskLevel.LOW,
            actions=[
                AgentAction(
                    action_type="create_work_item",
                    summary=f"Stored local work item {work_item.work_item_id}.",
                    tool_name="local_board",
                    payload=details,
                ),
                notion_card_action,
                github_issue_action,
            ],
        )

    def _run_cursor(self, request: IncomingRequest, task: TaskRecord) -> AgentResult:
        plan = [
            "Analyze the relevant code paths and existing tests.",
            "Create a feature branch.",
            "Implement the scoped change behind tests.",
            "Open a PR and hand it to Releaser when merged.",
        ]
        pr_title = f"[Cursor] {task.task_id}: {_first_line(request.text, 56)}"
        pr_action = self.github_tool.prepare_pull_request(
            task=task,
            title=pr_title,
            summary="\n".join(f"- {item}" for item in plan),
        )
        details = {
            "implementation_plan": plan,
            "proposed_pull_request_title": pr_title,
            "github_action": pr_action.payload,
        }
        return AgentResult(
            agent_name="cursor",
            summary="Cursor prepared a code implementation plan and PR proposal.",
            details=details,
            status=TaskStatus.COMPLETED,
            risk_level=RiskLevel.MEDIUM,
            actions=[pr_action],
        )

    def _run_codex(self, request: IncomingRequest, task: TaskRecord) -> AgentResult:
        plan = [
            "Locate the relevant code paths and existing tests.",
            "Make the smallest implementation that satisfies the request.",
            "Run the focused test suite and capture any remaining gaps.",
            "Prepare a PR handoff with risk notes and rollout guidance.",
        ]
        pr_title = f"[Codex] {task.task_id}: {_first_line(request.text, 56)}"
        pr_action = self.github_tool.prepare_pull_request(
            task=task,
            title=pr_title,
            summary="\n".join(f"- {item}" for item in plan),
        )
        details = {
            "implementation_plan": plan,
            "proposed_pull_request_title": pr_title,
            "github_action": pr_action.payload,
            "handoff": "Codex is queued for implementation planning through Slack.",
        }
        return AgentResult(
            agent_name="codex",
            summary="Codex prepared an implementation plan and PR handoff.",
            details=details,
            status=TaskStatus.COMPLETED,
            risk_level=RiskLevel.MEDIUM,
            actions=[pr_action],
        )

    def _run_gemini(self, request: IncomingRequest, task: TaskRecord) -> AgentResult:
        analysis_points = [
            "Frame the question and identify missing context.",
            "Compare likely options and implementation tradeoffs.",
            "Call out assumptions that should be validated before build.",
            "Recommend the next agent handoff.",
        ]
        body = "\n".join(
            [
                f"# Gemini analysis for {task.task_id}",
                "",
                f"Source request: {request.text}",
                "",
                "## Analysis Plan",
                *[f"- {item}" for item in analysis_points],
                "",
                "## Recommended Handoff",
                "- Backlogger if the request still needs ticket shaping",
                "- Codex or Cursor if implementation can start",
                "- Governance if policy, privacy, or production risk appears",
            ]
        )
        note_path = self.docs_tool.write_note(
            task=task,
            title=f"gemini-{_first_line(request.text, 40)}",
            body=body,
        )
        action = AgentAction(
            action_type="write_analysis",
            summary=f"Wrote Gemini analysis note at {note_path}.",
            tool_name="docs",
            payload={"note_path": str(note_path)},
        )
        return AgentResult(
            agent_name="gemini",
            summary="Gemini prepared a research and tradeoff analysis note.",
            details={
                "analysis_plan": analysis_points,
                "note_path": str(note_path),
                "recommended_next_agent": "codex",
            },
            status=TaskStatus.COMPLETED,
            risk_level=RiskLevel.LOW,
            actions=[action],
        )

    def _run_claude(self, request: IncomingRequest, task: TaskRecord) -> AgentResult:
        memo_sections = [
            "Problem and user outcome",
            "Proposed scope",
            "Acceptance criteria",
            "Risks and open questions",
            "Recommended next step",
        ]
        body = "\n".join(
            [
                f"# Claude product memo for {task.task_id}",
                "",
                f"Source request: {request.text}",
                "",
                "## Memo Structure",
                *[f"- {section}" for section in memo_sections],
                "",
                "## Draft Recommendation",
                "- Convert this into a backlog card if ownership or acceptance criteria are unclear.",
                "- Send to Codex or Cursor once the implementation boundary is confirmed.",
            ]
        )
        note_path = self.docs_tool.write_note(
            task=task,
            title=f"claude-{_first_line(request.text, 40)}",
            body=body,
        )
        action = AgentAction(
            action_type="write_product_memo",
            summary=f"Wrote Claude product memo at {note_path}.",
            tool_name="docs",
            payload={"note_path": str(note_path)},
        )
        return AgentResult(
            agent_name="claude",
            summary="Claude drafted a product and decision memo.",
            details={
                "memo_sections": memo_sections,
                "note_path": str(note_path),
                "recommended_next_agent": "backlogger",
            },
            status=TaskStatus.COMPLETED,
            risk_level=RiskLevel.LOW,
            actions=[action],
        )

    def _run_reviewer(self, request: IncomingRequest, task: TaskRecord) -> AgentResult:
        checklist = [
            "Check security implications.",
            "Check style and architecture alignment.",
            "Check tests and edge cases.",
            "Check dependency and secret exposure risk.",
        ]
        return AgentResult(
            agent_name="reviewer",
            summary="Generated a review checklist for the proposed change.",
            details={"review_checklist": checklist, "source_request": request.text},
            status=TaskStatus.COMPLETED,
            risk_level=RiskLevel.MEDIUM,
        )

    def _run_releaser(self, request: IncomingRequest, task: TaskRecord) -> AgentResult:
        notes = [
            f"Release candidate for task {task.task_id}",
            f"Summary: {_first_line(request.text, 90)}",
            "Change type: feature or operational update",
            "Internal notes: summarize what changed since the last release",
            "Public changelog: update after approval",
            "Action: deployment requires human approval",
        ]
        changelog_path = self.docs_tool.append_changelog_entry(
            task=task,
            lines=[f"- {_first_line(request.text, 120)}", "- Deployment pending approval"],
        )
        actions = [
            AgentAction(
                action_type="write_changelog",
                summary=f"Prepared changelog entry at {changelog_path}.",
                tool_name="docs",
                payload={"changelog_path": str(changelog_path)},
            ),
            AgentAction(
                action_type="deploy_release",
                summary="Deployment request requires approval before execution.",
                tool_name="release_pipeline",
                requires_approval=True,
                approval_action="deploy_release",
                payload={"release_notes": notes},
            )
        ]
        return AgentResult(
            agent_name="releaser",
            summary="Releaser prepared release notes, changelog copy, and deployment approval.",
            details={"release_notes": notes, "changelog_path": str(changelog_path)},
            status=TaskStatus.WAITING_FOR_APPROVAL,
            risk_level=RiskLevel.HIGH,
            actions=actions,
        )

    def _run_product_planner(
        self, request: IncomingRequest, task: TaskRecord
    ) -> AgentResult:
        return self._run_grace(request, task)

    def _run_backlog(self, request: IncomingRequest, task: TaskRecord) -> AgentResult:
        return self._run_backlogger(request, task)

    def _run_coding(self, request: IncomingRequest, task: TaskRecord) -> AgentResult:
        return self._run_cursor(request, task)

    def _run_release(self, request: IncomingRequest, task: TaskRecord) -> AgentResult:
        return self._run_releaser(request, task)

    def _run_documentation(
        self, request: IncomingRequest, task: TaskRecord
    ) -> AgentResult:
        body = "\n".join(
            [
                f"# Documentation update for {task.task_id}",
                "",
                f"Source request: {request.text}",
                "",
                "## What changed",
                "- Placeholder summary generated by Documentation Agent",
                "",
                "## Follow-up",
                "- Link related ticket, PR, and release once available",
            ]
        )
        note_path = self.docs_tool.write_note(
            task=task,
            title=_first_line(request.text, 48),
            body=body,
        )
        return AgentResult(
            agent_name="documentation",
            summary=f"Wrote documentation note at `{note_path}`.",
            details={"note_path": str(note_path)},
            status=TaskStatus.COMPLETED,
            risk_level=RiskLevel.LOW,
            actions=[
                AgentAction(
                    action_type="write_documentation",
                    summary=f"Updated local docs at {note_path.name}.",
                    tool_name="docs",
                    payload={"note_path": str(note_path)},
                )
            ],
        )

    def _run_governance(
        self, request: IncomingRequest, task: TaskRecord
    ) -> AgentResult:
        assessment = self.reasoner.assess_risk(request.text) if self.reasoner.enabled else None
        risk = assessment or heuristic_risk(request.text)
        level = RiskLevel(str(risk["risk_level"]))
        actions: list[AgentAction] = []
        status = TaskStatus.COMPLETED
        if risk.get("requires_approval"):
            actions.append(
                AgentAction(
                    action_type="governance_hold",
                    summary="High-risk action requires explicit human approval.",
                    tool_name="governance",
                    requires_approval=True,
                    approval_action="governance_approval",
                    payload=risk,
                )
            )
            status = TaskStatus.WAITING_FOR_APPROVAL
        return AgentResult(
            agent_name="governance",
            summary=f"Completed risk check with `{level}` risk.",
            details=risk,
            status=status,
            risk_level=level,
            actions=actions,
        )
