from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class TaskStatus(StrEnum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    WAITING_FOR_APPROVAL = "waiting_for_approval"
    WAITING_FOR_INPUT = "waiting_for_input"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class WorkItemStatus(StrEnum):
    TRIAGE = "triage"
    TODO = "todo"
    DOING = "doing"
    DONE = "done"


@dataclass(slots=True)
class TaskRecord:
    task_id: str
    channel_id: str
    requested_by: str
    source_text: str
    thread_ts: str | None
    assigned_agent: str
    status: TaskStatus
    risk_level: RiskLevel
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)


@dataclass(slots=True)
class ApprovalRecord:
    approval_id: str
    task_id: str
    requested_action: str
    requested_by: str
    channel_id: str
    status: ApprovalStatus = ApprovalStatus.PENDING
    approved_by: str | None = None
    details: dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)


@dataclass(slots=True)
class WorkItemRecord:
    work_item_id: str
    task_id: str
    title: str
    description: str
    acceptance_criteria: list[str]
    dependencies: list[str]
    source_thread: str | None
    confidence_score: int
    status: WorkItemStatus = WorkItemStatus.TRIAGE
    provider: str = "local"
    external_id: str | None = None
    created_at: str = field(default_factory=utc_now_iso)


@dataclass(slots=True)
class AgentAction:
    action_type: str
    summary: str
    tool_name: str | None = None
    requires_approval: bool = False
    approval_action: str | None = None
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class AgentResult:
    agent_name: str
    summary: str
    details: dict[str, Any]
    status: TaskStatus
    risk_level: RiskLevel
    actions: list[AgentAction] = field(default_factory=list)
    follow_up_questions: list[str] = field(default_factory=list)


@dataclass(slots=True)
class RouteDecision:
    agent_name: str
    confidence: float
    rationale: str


@dataclass(slots=True)
class IncomingRequest:
    source: str
    channel_id: str
    user_id: str
    text: str
    thread_ts: str | None
    command: str | None = None
    raw_payload: dict[str, Any] = field(default_factory=dict)
