from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import httpx
import yaml

from .settings import Settings


ACTIVE_STATUSES = {
    "open",
    "queued",
    "ready",
    "in_progress",
    "review",
}
BLOCKED_STATUSES = {"blocked", "blocked_by_data_prerequisite", "blocked_by_human"}
DONE_STATUSES = {"done", "shipped"}


@dataclass(slots=True)
class PropertyPeekStory:
    id: str
    name: str
    epic: str
    milestone: str
    status: str
    points: int
    agents: list[str]
    supervisor: str
    blocker: str | None
    depends_on: list[str]
    blocks: list[str]
    story: str
    acceptance: str
    evidence: list[str]
    notes: str
    board_only: bool = False

    @classmethod
    def from_feature(cls, feature: dict[str, Any], current_milestone: str) -> "PropertyPeekStory":
        epic = str(feature.get("epic") or "")
        milestone = str(feature.get("milestone") or _infer_milestone(epic) or current_milestone)
        return cls(
            id=str(feature.get("id", "")).strip(),
            name=str(feature.get("name", "")).strip(),
            epic=epic,
            milestone=milestone,
            status=str(feature.get("status", "open")).strip(),
            points=int(feature.get("points") or 0),
            agents=[str(item) for item in _as_list(feature.get("agents"))],
            supervisor=str(feature.get("supervisor") or "").strip(),
            blocker=_clean_optional(feature.get("blocker")),
            depends_on=[str(item) for item in _as_list(feature.get("depends_on"))],
            blocks=[str(item) for item in _as_list(feature.get("blocks"))],
            story=str(feature.get("story") or "").strip(),
            acceptance=str(feature.get("acceptance") or "").strip(),
            evidence=[str(item) for item in _as_list(feature.get("evidence"))],
            notes=str(feature.get("notes") or feature.get("review_notes") or "").strip(),
        )

    @property
    def notion_status(self) -> str:
        normalized = self.status.lower()
        if normalized in DONE_STATUSES:
            return "done"
        if normalized in {"in_progress", "review"}:
            return "doing"
        if normalized in BLOCKED_STATUSES:
            return "triage"
        return "todo"

    @property
    def is_blocked(self) -> bool:
        return self.status.lower() in BLOCKED_STATUSES or bool(self.blocker)


@dataclass(slots=True)
class PropertyPeekContext:
    project_root: Path
    backlog_path: Path
    roster_path: Path
    board_path: Path
    active_milestone: str
    m0_status: str
    stories: list[PropertyPeekStory]
    roster: dict[str, str]
    board_story_ids: list[str]

    @property
    def story_by_id(self) -> dict[str, PropertyPeekStory]:
        return {story.id: story for story in self.stories}

    @property
    def board_only_story_ids(self) -> list[str]:
        backlog_ids = set(self.story_by_id)
        return sorted(story_id for story_id in self.board_story_ids if story_id not in backlog_ids)

    def unblocked_stories(self, *, include_in_progress: bool = True) -> list[PropertyPeekStory]:
        story_by_id = self.story_by_id
        candidates: list[PropertyPeekStory] = []
        for story in self.stories:
            if story.status.lower() not in ACTIVE_STATUSES:
                continue
            if story.status.lower() == "in_progress" and not include_in_progress:
                continue
            if story.is_blocked:
                continue
            if all(story_by_id.get(dep, _done_stub(dep)).status.lower() in DONE_STATUSES for dep in story.depends_on):
                candidates.append(story)
        return sorted(candidates, key=_story_sort_key)

    def summary(self) -> dict[str, Any]:
        counts: dict[str, int] = {}
        for story in self.stories:
            counts[story.status] = counts.get(story.status, 0) + 1
        return {
            "project_root": str(self.project_root),
            "backlog_path": str(self.backlog_path),
            "active_milestone": self.active_milestone,
            "m0_status": self.m0_status,
            "story_count": len(self.stories),
            "status_counts": counts,
            "board_only_story_ids": self.board_only_story_ids,
            "unblocked_story_ids": [story.id for story in self.unblocked_stories()[:12]],
            "roster_agents": sorted(self.roster),
        }


def load_propertypeek_context(settings: Settings) -> PropertyPeekContext:
    backlog_path = settings.pp_backlog_path
    roster_path = settings.pp_agent_roster_path
    board_path = settings.pp_board_path
    project_root = settings.pp_project_root
    assert backlog_path is not None
    assert roster_path is not None
    assert board_path is not None
    assert project_root is not None

    if not backlog_path.exists():
        raise FileNotFoundError(f"PropertyPeek backlog not found: {backlog_path}")
    raw = yaml.safe_load(backlog_path.read_text(encoding="utf-8-sig"))
    metadata = raw.get("metadata", {}) if isinstance(raw, dict) else {}
    current_milestone = str(metadata.get("current_milestone") or "M2")
    m0_status = _milestone_status(raw, "M0")
    stories = [
        PropertyPeekStory.from_feature(feature, current_milestone)
        for feature in raw.get("features", [])
        if isinstance(feature, dict) and feature.get("id")
    ]
    return PropertyPeekContext(
        project_root=project_root,
        backlog_path=backlog_path,
        roster_path=roster_path,
        board_path=board_path,
        active_milestone=current_milestone,
        m0_status=m0_status,
        stories=stories,
        roster=parse_roster(roster_path),
        board_story_ids=parse_board_story_ids(board_path),
    )


def parse_roster(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    roster: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith("| `"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        agent = cells[0].strip("` ")
        persona = cells[1].strip("` ")
        if agent and persona and agent != "agent_id" and persona.endswith(".md"):
            roster[agent] = persona
    return roster


def parse_board_story_ids(path: Path) -> list[str]:
    if not path.exists():
        return []
    ids = set(re.findall(r"\bF\d+\.\d+[a-z]?\b", path.read_text(encoding="utf-8-sig")))
    return sorted(ids)


def select_smoke_story(context: PropertyPeekContext) -> PropertyPeekStory:
    if "F6.1c" in context.board_only_story_ids:
        return PropertyPeekStory(
            id="F6.1c",
            name="Comparable-sales feature engineering",
            epic="E6",
            milestone="M2",
            status="in_progress",
            points=5,
            agents=["ml-trainer"],
            supervisor="DataScientist",
            blocker=None,
            depends_on=["F6.1a", "F8.6", "F8.7"],
            blocks=["F6.2"],
            story=(
                "Comparable-sales feature engineering scoped from Board.md as the "
                "pre-F6.2 PropertyPeek smoke story."
            ),
            acceptance=(
                "k=5 comps by suburb, bedrooms, bathrooms and land band; 90-day "
                "window; vault leakage guard; DataScientist INCLUDE or DROP decision "
                "before F6.2."
            ),
            evidence=[],
            notes="Board-only story detected; backlog.yaml should be reconciled before real execution.",
            board_only=True,
        )
    stories = context.unblocked_stories()
    if stories:
        return stories[0]
    active = [story for story in context.stories if story.status.lower() in ACTIVE_STATUSES]
    if active:
        return sorted(active, key=_story_sort_key)[0]
    raise RuntimeError("No active PropertyPeek story could be selected for smoke.")


def render_story_ticket(context: PropertyPeekContext, story: PropertyPeekStory) -> str:
    board_warning = (
        " This story is present in Board.md but missing from backlog.yaml; smoke must flag reconciliation."
        if story.board_only
        else ""
    )
    return (
        f"ticket PropertyPeek {story.id}: {story.name}. "
        f"Milestone {story.milestone}; status {story.status}; points {story.points}; "
        f"owner agent(s) {', '.join(story.agents) or 'unknown'}; supervisor {story.supervisor or 'unknown'}. "
        f"Story: {story.story or 'No story text captured.'} "
        f"Acceptance: {story.acceptance or 'No acceptance captured.'} "
        f"Dependencies: {', '.join(story.depends_on) or 'none'}. "
        f"Evidence paths: {', '.join(story.evidence) or 'none yet'}. "
        "This is an orchestration smoke only: create the Slack/Notion/GitHub handoff, "
        "do not run model training, scrapers, migrations, or production changes."
        f"{board_warning}"
    )


class PropertyPeekNotionMirror:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def upsert_story(self, story: PropertyPeekStory) -> dict[str, Any]:
        if not (self.settings.notion_token and self.settings.notion_database_id):
            return {"mode": "dry_run", "story_id": story.id, "reason": "notion_not_configured"}
        existing = self._find_existing(story)
        properties = self._properties_for(story)
        try:
            with httpx.Client(timeout=20.0) as client:
                if existing:
                    response = client.patch(
                        f"https://api.notion.com/v1/pages/{existing['id']}",
                        headers=self._headers(),
                        json={"properties": properties},
                    )
                    response.raise_for_status()
                    page = response.json()
                    return {
                        "mode": "updated",
                        "story_id": story.id,
                        "page_id": page["id"],
                        "page_url": page.get("url"),
                    }
                response = client.post(
                    "https://api.notion.com/v1/pages",
                    headers=self._headers(),
                    json={
                        "parent": {"database_id": self.settings.notion_database_id},
                        "properties": properties,
                        "children": self._children_for(story),
                    },
                )
                response.raise_for_status()
                page = response.json()
                return {
                    "mode": "created",
                    "story_id": story.id,
                    "page_id": page["id"],
                    "page_url": page.get("url"),
                }
        except httpx.HTTPStatusError as exc:
            return {
                "mode": "error",
                "story_id": story.id,
                "error_status": exc.response.status_code,
                "error_message": _http_error_message(exc),
            }

    def _find_existing(self, story: PropertyPeekStory) -> dict[str, Any] | None:
        payload = {
            "filter": {
                "property": self.settings.notion_title_property,
                "title": {"contains": f"[PP {story.id}]"},
            },
            "page_size": 1,
        }
        with httpx.Client(timeout=20.0) as client:
            response = client.post(
                f"https://api.notion.com/v1/databases/{self.settings.notion_database_id}/query",
                headers=self._headers(),
                json=payload,
            )
            response.raise_for_status()
            results = response.json().get("results", [])
            return results[0] if results else None

    def _properties_for(self, story: PropertyPeekStory) -> dict[str, Any]:
        status_property_type = self.settings.notion_status_property_type.lower()
        if status_property_type not in {"select", "status"}:
            status_property_type = "select"
        return {
            self.settings.notion_title_property: {
                "title": [_notion_text(f"[PP {story.id}] {story.name}")]
            },
            self.settings.notion_status_property: {
                status_property_type: {
                    "name": _status_name(self.settings, story.notion_status)
                }
            },
        }

    def _children_for(self, story: PropertyPeekStory) -> list[dict[str, Any]]:
        lines = [
            f"Milestone: {story.milestone}",
            f"Backlog status: {story.status}",
            f"Owner agent(s): {', '.join(story.agents) or 'unknown'}",
            f"Supervisor: {story.supervisor or 'unknown'}",
            f"Points: {story.points}",
            f"Depends on: {', '.join(story.depends_on) or 'none'}",
            f"Blocks: {', '.join(story.blocks) or 'none'}",
            f"Blocker: {story.blocker or 'none'}",
            f"Evidence: {', '.join(story.evidence) or 'none yet'}",
        ]
        children = [_notion_heading("PropertyPeek Backlog Mirror")]
        children.extend(_notion_bullet(line) for line in lines)
        children.extend(
            [
                _notion_heading("Story"),
                _notion_paragraph(story.story or "No story text captured."),
                _notion_heading("Acceptance"),
                _notion_paragraph(story.acceptance or "No acceptance captured."),
            ]
        )
        if story.notes:
            children.extend([_notion_heading("Notes"), _notion_paragraph(story.notes[:1800])])
        return children

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.settings.notion_token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28",
        }


class PropertyPeekGitHubMirror:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def issue_status(self, story: PropertyPeekStory) -> dict[str, Any]:
        if not self.settings.github_repo:
            return {"mode": "dry_run", "story_id": story.id, "reason": "github_repo_not_configured"}
        if not self._repo_exists():
            return {
                "mode": "blocked_repo_missing",
                "story_id": story.id,
                "repository": self.settings.github_repo,
                "reason": "Repository is not reachable. Create it or authenticate GitHub API/CLI.",
            }
        if not self.settings.github_token:
            return self._queue_via_ssh_bridge(story)
        existing = self._find_existing(story)
        if existing:
            return {
                "mode": "exists",
                "story_id": story.id,
                "issue_url": existing.get("html_url"),
                "issue_number": existing.get("number"),
            }
        payload = {
            "title": self._issue_title(story),
            "body": self._issue_body(story),
            "labels": ["ai-agent", "propertypeek", "backlog"],
        }
        try:
            with httpx.Client(timeout=20.0) as client:
                response = client.post(
                    f"https://api.github.com/repos/{self.settings.github_repo}/issues",
                    headers=self._headers(),
                    json=payload,
                )
                response.raise_for_status()
                issue = response.json()
        except httpx.HTTPStatusError as exc:
            return {
                "mode": "error",
                "story_id": story.id,
                "error_status": exc.response.status_code,
                "error_message": _http_error_message(exc),
            }
        return {
            "mode": "created",
            "story_id": story.id,
            "issue_url": issue.get("html_url"),
            "issue_number": issue.get("number"),
        }

    def _queue_via_ssh_bridge(self, story: PropertyPeekStory) -> dict[str, Any]:
        from .schemas import RiskLevel, TaskRecord, TaskStatus
        from .tooling import GitHubTool

        task = TaskRecord(
            task_id=f"pp_{_safe_task_id(story.id)}",
            channel_id="propertypeek-sync",
            requested_by="propertypeek-sync",
            source_text=f"PropertyPeek backlog sync for {story.id}",
            thread_ts=f"propertypeek-{story.id}",
            assigned_agent="backlogger",
            status=TaskStatus.IN_PROGRESS,
            risk_level=RiskLevel.LOW,
        )
        action = GitHubTool(self.settings).create_issue(
            task=task,
            title=self._issue_title(story),
            description=self._issue_body(story),
            acceptance_criteria=[line for line in story.acceptance.splitlines() if line.strip()]
            or ["Acceptance criteria are captured in backlog.yaml"],
            dependencies=story.depends_on,
        )
        payload = dict(action.payload)
        payload.update({"story_id": story.id, "summary": action.summary})
        return payload

    def _repo_exists(self) -> bool:
        if self.settings.github_token:
            with httpx.Client(timeout=15.0) as client:
                response = client.get(
                    f"https://api.github.com/repos/{self.settings.github_repo}",
                    headers=self._headers(),
                )
                return response.status_code == 200
        ssh_repo = self.settings.github_ssh_repo
        if not ssh_repo:
            return False
        key_path = _local_ssh_key(self.settings)
        env = os.environ.copy()
        if key_path:
            env["GIT_SSH_COMMAND"] = (
                f'ssh -i "{key_path}" -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new'
            )
        completed = subprocess.run(
            ["git", "ls-remote", ssh_repo, "HEAD"],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            check=False,
        )
        return completed.returncode == 0

    def _find_existing(self, story: PropertyPeekStory) -> dict[str, Any] | None:
        query = f'repo:{self.settings.github_repo} is:issue in:title "[PP {story.id}]"'
        with httpx.Client(timeout=20.0) as client:
            response = client.get(
                "https://api.github.com/search/issues",
                headers=self._headers(),
                params={"q": query},
            )
            response.raise_for_status()
            items = response.json().get("items", [])
            return items[0] if items else None

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "slack-agent-team-propertypeek",
        }
        if self.settings.github_token:
            headers["Authorization"] = f"Bearer {self.settings.github_token}"
        return headers

    def _issue_title(self, story: PropertyPeekStory) -> str:
        return f"[PP {story.id}] {story.name}"

    def _issue_body(self, story: PropertyPeekStory) -> str:
        body = [
            f"PropertyPeek backlog story `{story.id}` mirrored from `backlog.yaml`.",
            "",
            "## Story",
            story.story or "No story text captured.",
            "",
            "## Acceptance",
            story.acceptance or "No acceptance captured.",
            "",
            "## Metadata",
            f"- Milestone: {story.milestone}",
            f"- Status: {story.status}",
            f"- Points: {story.points}",
            f"- Owner agents: {', '.join(story.agents) or 'unknown'}",
            f"- Supervisor: {story.supervisor or 'unknown'}",
            f"- Depends on: {', '.join(story.depends_on) or 'none'}",
            f"- Blocks: {', '.join(story.blocks) or 'none'}",
            f"- Evidence: {', '.join(story.evidence) or 'none yet'}",
        ]
        if story.blocker:
            body.append(f"- Blocker: {story.blocker}")
        return "\n".join(body)


def sync_propertypeek_backlog(
    settings: Settings,
    *,
    include_done: bool = False,
    statuses: set[str] | None = None,
    limit: int | None = None,
    notion: bool = True,
    github: bool = True,
) -> dict[str, Any]:
    context = load_propertypeek_context(settings)
    notion_mirror = PropertyPeekNotionMirror(settings)
    github_mirror = PropertyPeekGitHubMirror(settings)
    stories = []
    for story in context.stories:
        normalized = story.status.lower()
        if statuses and normalized not in statuses:
            continue
        if not include_done and normalized in DONE_STATUSES:
            continue
        stories.append(story)
    stories = sorted(stories, key=_story_sort_key)
    if limit is not None:
        stories = stories[:limit]

    results = []
    for story in stories:
        results.append(
            {
                "story": asdict(story),
                "notion": notion_mirror.upsert_story(story) if notion else {"mode": "skipped"},
                "github": github_mirror.issue_status(story) if github else {"mode": "skipped"},
            }
        )
    return {"context": context.summary(), "results": results}


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _clean_optional(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _infer_milestone(epic: str) -> str | None:
    match = re.match(r"E(\d+)", epic)
    if not match:
        return None
    number = int(match.group(1))
    if number <= 4:
        return "M0"
    if number <= 8:
        return "M2"
    return "M3"


def _milestone_status(raw: dict[str, Any], milestone_id: str) -> str:
    for milestone in raw.get("milestones", []):
        if isinstance(milestone, dict) and str(milestone.get("id")) == milestone_id:
            return str(milestone.get("status") or "")
    return ""


def _done_stub(story_id: str) -> PropertyPeekStory:
    return PropertyPeekStory(
        id=story_id,
        name=story_id,
        epic="",
        milestone="",
        status="missing",
        points=0,
        agents=[],
        supervisor="",
        blocker=None,
        depends_on=[],
        blocks=[],
        story="",
        acceptance="",
        evidence=[],
        notes="",
    )


def _story_sort_key(story: PropertyPeekStory) -> tuple[int, int, str]:
    status_rank = {
        "in_progress": 0,
        "review": 1,
        "open": 2,
        "queued": 3,
        "ready": 4,
    }.get(story.status.lower(), 9)
    return (status_rank, story.points, story.id)


def _safe_task_id(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]+", "_", value).strip("_") or "story"


def _status_name(settings: Settings, status: str) -> str:
    return {
        "triage": settings.notion_status_triage,
        "todo": settings.notion_status_todo,
        "doing": settings.notion_status_doing,
        "done": settings.notion_status_done,
    }.get(status, settings.notion_status_todo)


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


def _http_error_message(exc: httpx.HTTPStatusError) -> str:
    try:
        body = exc.response.json()
    except ValueError:
        return exc.response.text[:500]
    if isinstance(body, dict):
        return str(body.get("message") or body)[:500]
    return str(body)[:500]


def _local_ssh_key(settings: Settings) -> Path | None:
    if settings.github_ssh_key_path and settings.github_ssh_key_path.exists():
        return settings.github_ssh_key_path
    candidate = (
        settings.project_root.parents[1]
        / "system"
        / "generated-secrets"
        / "github-ssh"
        / "id_ed25519_github_machine"
    )
    return candidate if candidate.exists() else None


def json_default(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    return str(value)


def dumps(data: dict[str, Any]) -> str:
    return json.dumps(data, indent=2, default=json_default)
