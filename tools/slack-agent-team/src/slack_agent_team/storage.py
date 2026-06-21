from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from pathlib import Path
from typing import Any

from .schemas import (
    AgentAction,
    ApprovalRecord,
    ApprovalStatus,
    RiskLevel,
    TaskRecord,
    TaskStatus,
    WorkItemRecord,
    WorkItemStatus,
    utc_now_iso,
)


class Storage:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self._lock = threading.Lock()
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._lock, self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    channel_id TEXT NOT NULL,
                    requested_by TEXT NOT NULL,
                    source_text TEXT NOT NULL,
                    thread_ts TEXT,
                    assigned_agent TEXT NOT NULL,
                    status TEXT NOT NULL,
                    risk_level TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS approvals (
                    approval_id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL,
                    requested_action TEXT NOT NULL,
                    requested_by TEXT NOT NULL,
                    channel_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    approved_by TEXT,
                    details_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS work_items (
                    work_item_id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    acceptance_json TEXT NOT NULL,
                    dependencies_json TEXT NOT NULL,
                    source_thread TEXT,
                    confidence_score INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'triage',
                    provider TEXT NOT NULL,
                    external_id TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS audit_events (
                    event_id TEXT PRIMARY KEY,
                    task_id TEXT,
                    actor_type TEXT NOT NULL,
                    actor_name TEXT NOT NULL,
                    action TEXT NOT NULL,
                    details_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            work_item_columns = {
                row["name"]
                for row in connection.execute("PRAGMA table_info(work_items)").fetchall()
            }
            if "status" not in work_item_columns:
                connection.execute(
                    "ALTER TABLE work_items ADD COLUMN status TEXT NOT NULL DEFAULT 'triage'"
                )

    def create_task(
        self,
        channel_id: str,
        requested_by: str,
        source_text: str,
        thread_ts: str | None,
        assigned_agent: str,
        status: TaskStatus,
        risk_level: RiskLevel,
        metadata: dict[str, Any] | None = None,
    ) -> TaskRecord:
        now = utc_now_iso()
        task = TaskRecord(
            task_id=f"task_{uuid.uuid4().hex[:12]}",
            channel_id=channel_id,
            requested_by=requested_by,
            source_text=source_text,
            thread_ts=thread_ts,
            assigned_agent=assigned_agent,
            status=status,
            risk_level=risk_level,
            metadata=metadata or {},
            created_at=now,
            updated_at=now,
        )
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO tasks (
                    task_id, channel_id, requested_by, source_text, thread_ts,
                    assigned_agent, status, risk_level, metadata_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task.task_id,
                    task.channel_id,
                    task.requested_by,
                    task.source_text,
                    task.thread_ts,
                    task.assigned_agent,
                    task.status,
                    task.risk_level,
                    json.dumps(task.metadata),
                    task.created_at,
                    task.updated_at,
                ),
            )
        return task

    def update_task(
        self,
        task_id: str,
        *,
        assigned_agent: str | None = None,
        status: TaskStatus | None = None,
        risk_level: RiskLevel | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> TaskRecord:
        task = self.get_task(task_id)
        if task is None:
            raise KeyError(f"Task {task_id} not found.")
        if assigned_agent is not None:
            task.assigned_agent = assigned_agent
        if status is not None:
            task.status = status
        if risk_level is not None:
            task.risk_level = risk_level
        if metadata is not None:
            task.metadata = metadata
        task.updated_at = utc_now_iso()
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                UPDATE tasks
                SET assigned_agent = ?, status = ?, risk_level = ?, metadata_json = ?, updated_at = ?
                WHERE task_id = ?
                """,
                (
                    task.assigned_agent,
                    task.status,
                    task.risk_level,
                    json.dumps(task.metadata),
                    task.updated_at,
                    task.task_id,
                ),
            )
        return task

    def get_task(self, task_id: str) -> TaskRecord | None:
        with self._lock, self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM tasks WHERE task_id = ?",
                (task_id,),
            ).fetchone()
        return self._row_to_task(row) if row else None

    def list_tasks(self, limit: int = 25) -> list[TaskRecord]:
        with self._lock, self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM tasks ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [self._row_to_task(row) for row in rows]

    def find_latest_task_for_thread(
        self, channel_id: str, thread_ts: str | None
    ) -> TaskRecord | None:
        if thread_ts is None:
            return None
        with self._lock, self._connect() as connection:
            row = connection.execute(
                """
                SELECT * FROM tasks
                WHERE channel_id = ? AND thread_ts = ?
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (channel_id, thread_ts),
            ).fetchone()
        return self._row_to_task(row) if row else None

    def create_work_item(
        self,
        *,
        task_id: str,
        title: str,
        description: str,
        acceptance_criteria: list[str],
        dependencies: list[str],
        source_thread: str | None,
        confidence_score: int,
        status: WorkItemStatus = WorkItemStatus.TRIAGE,
        provider: str = "local",
        external_id: str | None = None,
    ) -> WorkItemRecord:
        work_item = WorkItemRecord(
            work_item_id=f"work_{uuid.uuid4().hex[:12]}",
            task_id=task_id,
            title=title,
            description=description,
            acceptance_criteria=acceptance_criteria,
            dependencies=dependencies,
            source_thread=source_thread,
            confidence_score=confidence_score,
            status=status,
            provider=provider,
            external_id=external_id,
        )
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO work_items (
                    work_item_id, task_id, title, description, acceptance_json,
                    dependencies_json, source_thread, confidence_score, status, provider,
                    external_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    work_item.work_item_id,
                    work_item.task_id,
                    work_item.title,
                    work_item.description,
                    json.dumps(work_item.acceptance_criteria),
                    json.dumps(work_item.dependencies),
                    work_item.source_thread,
                    work_item.confidence_score,
                    work_item.status,
                    work_item.provider,
                    work_item.external_id,
                    work_item.created_at,
                ),
            )
        return work_item

    def list_work_items_for_task(self, task_id: str) -> list[WorkItemRecord]:
        with self._lock, self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM work_items WHERE task_id = ? ORDER BY created_at ASC",
                (task_id,),
            ).fetchall()
        return [self._row_to_work_item(row) for row in rows]

    def list_work_items(
        self,
        *,
        limit: int = 50,
        status: WorkItemStatus | None = None,
    ) -> list[WorkItemRecord]:
        query = "SELECT * FROM work_items"
        params: list[Any] = []
        if status is not None:
            query += " WHERE status = ?"
            params.append(str(status))
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self._lock, self._connect() as connection:
            rows = connection.execute(query, tuple(params)).fetchall()
        return [self._row_to_work_item(row) for row in rows]

    def create_approval(
        self,
        *,
        task_id: str,
        requested_action: str,
        requested_by: str,
        channel_id: str,
        details: dict[str, Any] | None = None,
    ) -> ApprovalRecord:
        approval = ApprovalRecord(
            approval_id=f"approval_{uuid.uuid4().hex[:12]}",
            task_id=task_id,
            requested_action=requested_action,
            requested_by=requested_by,
            channel_id=channel_id,
            details=details or {},
        )
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO approvals (
                    approval_id, task_id, requested_action, requested_by, channel_id,
                    status, approved_by, details_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    approval.approval_id,
                    approval.task_id,
                    approval.requested_action,
                    approval.requested_by,
                    approval.channel_id,
                    approval.status,
                    approval.approved_by,
                    json.dumps(approval.details),
                    approval.created_at,
                    approval.updated_at,
                ),
            )
        return approval

    def update_approval(
        self, approval_id: str, status: ApprovalStatus, approved_by: str
    ) -> ApprovalRecord:
        approval = self.get_approval(approval_id)
        if approval is None:
            raise KeyError(f"Approval {approval_id} not found.")
        approval.status = status
        approval.approved_by = approved_by
        approval.updated_at = utc_now_iso()
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                UPDATE approvals
                SET status = ?, approved_by = ?, updated_at = ?
                WHERE approval_id = ?
                """,
                (
                    approval.status,
                    approval.approved_by,
                    approval.updated_at,
                    approval.approval_id,
                ),
            )
        return approval

    def get_approval(self, approval_id: str) -> ApprovalRecord | None:
        with self._lock, self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM approvals WHERE approval_id = ?",
                (approval_id,),
            ).fetchone()
        return self._row_to_approval(row) if row else None

    def list_approvals(
        self,
        *,
        limit: int = 25,
        status: ApprovalStatus | None = None,
    ) -> list[ApprovalRecord]:
        query = "SELECT * FROM approvals"
        params: list[Any] = []
        if status is not None:
            query += " WHERE status = ?"
            params.append(str(status))
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self._lock, self._connect() as connection:
            rows = connection.execute(query, tuple(params)).fetchall()
        return [self._row_to_approval(row) for row in rows]

    def log_event(
        self,
        *,
        task_id: str | None,
        actor_type: str,
        actor_name: str,
        action: str,
        details: dict[str, Any] | list[dict[str, Any]] | str,
    ) -> None:
        with self._lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO audit_events (
                    event_id, task_id, actor_type, actor_name, action, details_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"evt_{uuid.uuid4().hex[:12]}",
                    task_id,
                    actor_type,
                    actor_name,
                    action,
                    json.dumps(details),
                    utc_now_iso(),
                ),
            )

    def list_audit_events(self, task_id: str | None = None) -> list[dict[str, Any]]:
        query = "SELECT * FROM audit_events"
        params: tuple[Any, ...] = ()
        if task_id is not None:
            query += " WHERE task_id = ?"
            params = (task_id,)
        query += " ORDER BY created_at ASC"
        with self._lock, self._connect() as connection:
            rows = connection.execute(query, params).fetchall()
        return [
            {
                "event_id": row["event_id"],
                "task_id": row["task_id"],
                "actor_type": row["actor_type"],
                "actor_name": row["actor_name"],
                "action": row["action"],
                "details": json.loads(row["details_json"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def _row_to_task(self, row: sqlite3.Row) -> TaskRecord:
        return TaskRecord(
            task_id=row["task_id"],
            channel_id=row["channel_id"],
            requested_by=row["requested_by"],
            source_text=row["source_text"],
            thread_ts=row["thread_ts"],
            assigned_agent=row["assigned_agent"],
            status=TaskStatus(row["status"]),
            risk_level=RiskLevel(row["risk_level"]),
            metadata=json.loads(row["metadata_json"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def _row_to_approval(self, row: sqlite3.Row) -> ApprovalRecord:
        return ApprovalRecord(
            approval_id=row["approval_id"],
            task_id=row["task_id"],
            requested_action=row["requested_action"],
            requested_by=row["requested_by"],
            channel_id=row["channel_id"],
            status=ApprovalStatus(row["status"]),
            approved_by=row["approved_by"],
            details=json.loads(row["details_json"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def _row_to_work_item(self, row: sqlite3.Row) -> WorkItemRecord:
        return WorkItemRecord(
            work_item_id=row["work_item_id"],
            task_id=row["task_id"],
            title=row["title"],
            description=row["description"],
            acceptance_criteria=json.loads(row["acceptance_json"]),
            dependencies=json.loads(row["dependencies_json"]),
            source_thread=row["source_thread"],
            confidence_score=row["confidence_score"],
            status=WorkItemStatus(row["status"]),
            provider=row["provider"],
            external_id=row["external_id"],
            created_at=row["created_at"],
        )
