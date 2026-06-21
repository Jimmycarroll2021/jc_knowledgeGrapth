from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import httpx

from .schemas import AgentAction, TaskRecord, WorkItemRecord, WorkItemStatus
from .settings import Settings
from .storage import Storage


class LocalBacklogTool:
    def __init__(self, storage: Storage) -> None:
        self.storage = storage

    def create_work_item(
        self,
        *,
        task: TaskRecord,
        title: str,
        description: str,
        acceptance_criteria: list[str],
        dependencies: list[str],
        confidence_score: int,
        status: WorkItemStatus = WorkItemStatus.TRIAGE,
    ) -> WorkItemRecord:
        return self.storage.create_work_item(
            task_id=task.task_id,
            title=title,
            description=description,
            acceptance_criteria=acceptance_criteria,
            dependencies=dependencies,
            source_thread=task.thread_ts,
            confidence_score=confidence_score,
            status=status,
        )


class GitHubTool:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def create_issue(
        self,
        *,
        task: TaskRecord,
        title: str,
        description: str,
        acceptance_criteria: list[str],
        dependencies: list[str],
    ) -> AgentAction:
        issue_body_lines = [
            description.strip(),
            "",
            "## Acceptance criteria",
        ]
        issue_body_lines.extend(f"- {item}" for item in acceptance_criteria)
        issue_body_lines.extend(["", "## Dependencies"])
        if dependencies:
            issue_body_lines.extend(f"- {item}" for item in dependencies)
        else:
            issue_body_lines.append("- None captured yet")
        issue_body_lines.extend(
            [
                "",
                "## Agent metadata",
                f"- Task ID: {task.task_id}",
                f"- Requested by: {task.requested_by}",
                f"- Source thread: {task.thread_ts or 'n/a'}",
                f"- Slack-Agent-Task: {task.task_id}",
            ]
        )
        payload = {
            "repository": self.settings.github_repo,
            "title": title,
            "body": "\n".join(issue_body_lines),
            "labels": ["ai-agent", "backlog"],
            "mode": "dry-run",
        }
        if not (
            self.settings.github_issues_enabled
            and self.settings.github_token
            and self.settings.github_repo
        ):
            if self._ssh_issue_bridge_available():
                return self._queue_issue_via_ssh_bridge(
                    task=task,
                    title=title,
                    body=payload["body"],
                    labels=payload["labels"],
                    payload=payload,
                )
            return AgentAction(
                action_type="create_issue",
                summary=f"Prepared dry-run GitHub issue proposal for `{title}`.",
                tool_name="github",
                payload=payload,
            )

        try:
            with httpx.Client(timeout=15.0) as client:
                response = client.post(
                    f"https://api.github.com/repos/{self.settings.github_repo}/issues",
                    headers={
                        "Authorization": f"Bearer {self.settings.github_token}",
                        "Accept": "application/vnd.github+json",
                        "X-GitHub-Api-Version": "2022-11-28",
                    },
                    json={
                        "title": title,
                        "body": payload["body"],
                        "labels": payload["labels"],
                    },
                )
                response.raise_for_status()
                issue = response.json()
        except httpx.HTTPStatusError as exc:
            payload.update(_http_error_payload(exc))
            return AgentAction(
                action_type="create_issue",
                summary=(
                    f"GitHub issue creation failed for `{title}`; kept the local proposal."
                ),
                tool_name="github",
                payload=payload,
            )

        payload.update(
            {
                "mode": "live",
                "issue_number": issue["number"],
                "issue_url": issue["html_url"],
                "external_id": str(issue["number"]),
            }
        )
        return AgentAction(
            action_type="create_issue",
            summary=f"Created GitHub issue #{issue['number']} for `{title}`.",
            tool_name="github",
            payload=payload,
        )

    def prepare_pull_request(
        self, *, task: TaskRecord, title: str, summary: str
    ) -> AgentAction:
        branch_name = (
            "agent/"
            + task.assigned_agent.replace("_", "-")
            + "-"
            + task.task_id.replace("task_", "")
        )
        payload = {
            "repository": self.settings.github_repo,
            "branch_name": branch_name,
            "pull_request_title": title,
            "pull_request_body": summary,
            "mode": "live" if self.settings.github_token and self.settings.github_repo else "dry-run",
        }
        return AgentAction(
            action_type="prepare_pull_request",
            summary=(
                f"Prepared PR proposal on `{branch_name}`"
                if payload["mode"] == "live"
                else f"Prepared dry-run PR proposal on `{branch_name}`"
            ),
            tool_name="github",
            payload=payload,
        )

    def _ssh_issue_bridge_available(self) -> bool:
        return bool(
            self.settings.github_issue_bridge_enabled
            and self.settings.github_repo
            and self.settings.github_ssh_repo
            and self.settings.github_ssh_key_path
            and self.settings.github_ssh_key_path.exists()
            and self.settings.github_issue_bridge_path
        )

    def _queue_issue_via_ssh_bridge(
        self,
        *,
        task: TaskRecord,
        title: str,
        body: str,
        labels: list[str],
        payload: dict[str, Any],
    ) -> AgentAction:
        try:
            worktree = self._prepare_issue_bridge_worktree()
            request_dir = worktree / ".github" / "slack-agent-issues"
            request_dir.mkdir(parents=True, exist_ok=True)
            request_path = request_dir / f"{task.task_id}.json"
            request_path.write_text(
                json.dumps(
                    {
                        "task_id": task.task_id,
                        "title": title,
                        "body": body,
                        "labels": labels,
                    },
                    indent=2,
                    sort_keys=True,
                )
                + "\n",
                encoding="utf-8",
            )
            self._git(worktree, "add", str(request_path.relative_to(worktree)))
            commit = self._git(
                worktree,
                "commit",
                "-m",
                f"Queue Slack agent issue {task.task_id}",
                check=False,
            )
            if commit.returncode == 0:
                self._git(worktree, "push", "origin", self.settings.github_default_base_branch)
            payload.update(
                {
                    "mode": "ssh-bridge",
                    "request_path": str(request_path.relative_to(worktree)),
                    "bridge_repository": self.settings.github_ssh_repo,
                    "commit_created": commit.returncode == 0,
                }
            )
            return AgentAction(
                action_type="create_issue",
                summary=f"Queued GitHub issue request via SSH bridge for `{title}`.",
                tool_name="github",
                payload=payload,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            payload.update(
                {
                    "mode": "error",
                    "error_message": str(exc)[:500],
                    "bridge_repository": self.settings.github_ssh_repo,
                }
            )
            return AgentAction(
                action_type="create_issue",
                summary=f"GitHub SSH issue bridge failed for `{title}`; kept the local proposal.",
                tool_name="github",
                payload=payload,
            )

    def _prepare_issue_bridge_worktree(self) -> Path:
        repo_slug = re.sub(r"[^A-Za-z0-9_.-]+", "__", self.settings.github_repo or "repo")
        worktree = self.settings.github_issue_bridge_path / repo_slug
        if (worktree / ".git").exists():
            self._git(worktree, "pull", "--rebase", "origin", self.settings.github_default_base_branch)
        else:
            worktree.parent.mkdir(parents=True, exist_ok=True)
            self._git(
                worktree.parent,
                "clone",
                self.settings.github_ssh_repo,
                str(worktree),
                env=self._git_env(),
            )
        self._git(worktree, "checkout", self.settings.github_default_base_branch)
        self._git(worktree, "config", "user.name", "Slack Agent Team")
        self._git(worktree, "config", "user.email", "slack-agent-team@users.noreply.github.com")
        return worktree

    def _git(
        self,
        cwd: Path,
        *args: str,
        env: dict[str, str] | None = None,
        check: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        completed = subprocess.run(
            ["git", *args],
            cwd=cwd,
            env=env or self._git_env(),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        if check and completed.returncode != 0:
            raise subprocess.CalledProcessError(
                completed.returncode,
                completed.args,
                output=completed.stdout,
                stderr=completed.stderr,
            )
        return completed

    def _git_env(self) -> dict[str, str]:
        env = os.environ.copy()
        key_path = self._runtime_ssh_key_path()
        env["GIT_SSH_COMMAND"] = (
            f"ssh -i {key_path} -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
        )
        return env

    def _runtime_ssh_key_path(self) -> Path:
        source = self.settings.github_ssh_key_path
        runtime_dir = self.settings.github_issue_bridge_path / "runtime"
        runtime_dir.mkdir(parents=True, exist_ok=True)
        target = runtime_dir / "github_ssh_key"
        if not target.exists() or target.read_bytes() != source.read_bytes():
            shutil.copyfile(source, target)
        target.chmod(0o600)
        return target


class NotionTool:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def create_backlog_card(
        self,
        *,
        task: TaskRecord,
        work_item: WorkItemRecord,
    ) -> AgentAction:
        payload = {
            "database_id": self.settings.notion_database_id,
            "title": work_item.title,
            "status": work_item.status,
            "task_id": task.task_id,
            "source_thread": task.thread_ts,
            "mode": "dry-run",
        }
        if not (self.settings.notion_token and self.settings.notion_database_id):
            return AgentAction(
                action_type="create_notion_card",
                summary=f"Prepared dry-run Notion card for `{work_item.title}`.",
                tool_name="notion",
                payload=payload,
            )

        children = [
            _notion_paragraph(work_item.description),
            _notion_heading("Acceptance criteria"),
        ]
        children.extend(_notion_bullet(item) for item in work_item.acceptance_criteria)
        children.append(_notion_heading("Dependencies"))
        children.extend(
            _notion_bullet(item)
            for item in (work_item.dependencies or ["None captured yet"])
        )
        status_property_type = self.settings.notion_status_property_type.lower()
        if status_property_type not in {"select", "status"}:
            status_property_type = "select"
        response_payload = {
            "parent": {"database_id": self.settings.notion_database_id},
            "properties": {
                self.settings.notion_title_property: {
                    "title": [_notion_text(work_item.title)]
                },
                self.settings.notion_status_property: {
                    status_property_type: {
                        "name": _notion_status_name(self.settings, work_item.status)
                    }
                },
            },
            "children": children,
        }
        try:
            with httpx.Client(timeout=15.0) as client:
                response = client.post(
                    "https://api.notion.com/v1/pages",
                    headers={
                        "Authorization": f"Bearer {self.settings.notion_token}",
                        "Content-Type": "application/json",
                        "Notion-Version": "2022-06-28",
                    },
                    json=response_payload,
                )
                response.raise_for_status()
                page = response.json()
        except httpx.HTTPStatusError as exc:
            payload.update(_http_error_payload(exc))
            return AgentAction(
                action_type="create_notion_card",
                summary=(
                    f"Notion card creation failed for `{work_item.title}`; kept the local card."
                ),
                tool_name="notion",
                payload=payload,
            )

        payload.update(
            {
                "mode": "live",
                "page_id": page["id"],
                "page_url": page.get("url"),
            }
        )
        return AgentAction(
            action_type="create_notion_card",
            summary=f"Created Notion backlog card for `{work_item.title}`.",
            tool_name="notion",
            payload=payload,
        )


class DocsTool:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def write_note(self, *, task: TaskRecord, title: str, body: str) -> Path:
        safe_title = "".join(
            char if char.isalnum() or char in {"-", "_"} else "-"
            for char in title.lower().replace(" ", "-").replace("/", "-")
        ).strip("-")[:48] or "note"
        note_path = self.settings.docs_root / f"{task.task_id}-{safe_title}.md"
        note_path.write_text(body, encoding="utf-8")
        return note_path

    def append_changelog_entry(self, *, task: TaskRecord, lines: list[str]) -> Path:
        changelog_path = self.settings.docs_root / "CHANGELOG.md"
        if not changelog_path.exists():
            changelog_path.write_text("# Changelog\n\n", encoding="utf-8")
        entry = "\n".join(["", f"## {task.task_id}", *lines, ""])
        with changelog_path.open("a", encoding="utf-8") as handle:
            handle.write(entry)
        return changelog_path


def _notion_text(text: str) -> dict[str, Any]:
    return {"type": "text", "text": {"content": text[:2000]}}


def _notion_paragraph(text: str) -> dict[str, Any]:
    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {"rich_text": [_notion_text(text)]},
    }


def _notion_heading(text: str) -> dict[str, Any]:
    return {
        "object": "block",
        "type": "heading_3",
        "heading_3": {"rich_text": [_notion_text(text)]},
    }


def _notion_bullet(text: str) -> dict[str, Any]:
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {"rich_text": [_notion_text(text)]},
    }


def _notion_status_name(settings: Settings, status: WorkItemStatus) -> str:
    status_map = {
        WorkItemStatus.TRIAGE: settings.notion_status_triage,
        WorkItemStatus.TODO: settings.notion_status_todo,
        WorkItemStatus.DOING: settings.notion_status_doing,
        WorkItemStatus.DONE: settings.notion_status_done,
    }
    return status_map[status]


def _http_error_payload(exc: httpx.HTTPStatusError) -> dict[str, Any]:
    error_payload: dict[str, Any] = {
        "mode": "error",
        "error_status": exc.response.status_code,
    }
    try:
        body = exc.response.json()
    except ValueError:
        body = {"message": exc.response.text[:300]}
    if isinstance(body, dict):
        error_payload["error_code"] = str(body.get("code") or "")
        error_payload["error_message"] = str(body.get("message") or "")[:500]
    return error_payload


def json_dump(data: dict[str, Any]) -> str:
    return json.dumps(data, indent=2, sort_keys=True)
