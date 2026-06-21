from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def _path_from_env(value: str | None) -> Path | None:
    if not value:
        return None
    if os.name != "nt" and re.match(r"^[A-Za-z]:\\", value):
        normalized = value.replace("\\", "/")
        marker = "/propertypeek2.0"
        if marker in normalized:
            tail = normalized.split(marker, 1)[1].lstrip("/")
            return Path("/propertypeek2.0", *[part for part in tail.split("/") if part])
    return Path(value)


@dataclass(slots=True)
class Settings:
    project_root: Path
    app_env: str = "development"
    app_name: str = "Slack Agent Team"
    app_host: str = "127.0.0.1"
    app_port: int = 8088
    public_base_url: str | None = None
    database_path: Path | None = None
    docs_root: Path | None = None
    allow_insecure_local: bool = True
    slack_signing_secret: str | None = None
    slack_bot_token: str | None = None
    slack_default_channel: str = "#ai-command-centre"
    slack_approval_channel: str = "#human-approval"
    openai_api_key: str | None = None
    openai_model: str = "gpt-5"
    github_token: str | None = None
    github_repo: str | None = None
    github_issues_enabled: bool = True
    github_issue_bridge_enabled: bool = False
    github_ssh_repo: str | None = None
    github_ssh_key_path: Path | None = None
    github_issue_bridge_path: Path | None = None
    github_default_base_branch: str = "main"
    notion_token: str | None = None
    notion_database_id: str | None = None
    notion_title_property: str = "Name"
    notion_status_property: str = "Status"
    notion_status_property_type: str = "select"
    notion_status_triage: str = "Triage"
    notion_status_todo: str = "Todo"
    notion_status_doing: str = "Doing"
    notion_status_done: str = "Done"
    pp_project_root: Path | None = None
    pp_backlog_path: Path | None = None
    pp_agent_roster_path: Path | None = None
    pp_board_path: Path | None = None

    def __post_init__(self) -> None:
        if self.database_path is None:
            self.database_path = self.project_root / "data" / "agent_team.db"
        if self.docs_root is None:
            self.docs_root = self.project_root / "data" / "docs"
        if self.github_issue_bridge_path is None:
            self.github_issue_bridge_path = (
                self.project_root / "data" / "github-issue-bridge"
            )
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.docs_root.mkdir(parents=True, exist_ok=True)
        self.github_issue_bridge_path.mkdir(parents=True, exist_ok=True)
        if self.pp_project_root is None:
            self.pp_project_root = (
                Path.home()
                / "Pi-Sync"
                / "clawd"
                / "projects"
                / "propertypeek2.0"
            )
        if self.pp_backlog_path is None:
            self.pp_backlog_path = (
                self.pp_project_root
                / "Master Plan"
                / "Agile"
                / "02 Backlog"
                / "backlog.yaml"
            )
        if self.pp_agent_roster_path is None:
            self.pp_agent_roster_path = (
                self.pp_project_root / "Master Plan" / "Agile" / "AGENT-ROSTER.md"
            )
        if self.pp_board_path is None:
            self.pp_board_path = (
                self.pp_project_root / "Master Plan" / "Agile" / "03 Board" / "Board.md"
            )

    @classmethod
    def from_env(cls, project_root: Path) -> "Settings":
        env_file = project_root / ".env"
        if env_file.exists():
            for raw_line in env_file.read_text(encoding="utf-8-sig").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())

        database_path_raw = os.getenv("DATABASE_PATH")
        docs_root_raw = os.getenv("DOCS_ROOT")
        bridge_path_raw = os.getenv("GITHUB_ISSUE_BRIDGE_PATH")
        github_ssh_key_raw = os.getenv("GITHUB_SSH_KEY_PATH")
        pp_project_root_raw = os.getenv("PP_PROJECT_ROOT")
        pp_backlog_path_raw = os.getenv("PP_BACKLOG_PATH")
        pp_agent_roster_path_raw = os.getenv("PP_AGENT_ROSTER_PATH")
        pp_board_path_raw = os.getenv("PP_BOARD_PATH")
        database_path = (
            Path(database_path_raw)
            if database_path_raw
            else project_root / "data" / "agent_team.db"
        )
        docs_root = (
            Path(docs_root_raw) if docs_root_raw else project_root / "data" / "docs"
        )
        bridge_path = (
            Path(bridge_path_raw)
            if bridge_path_raw
            else project_root / "data" / "github-issue-bridge"
        )
        github_ssh_key_path = Path(github_ssh_key_raw) if github_ssh_key_raw else None
        pp_project_root = _path_from_env(pp_project_root_raw)
        pp_backlog_path = _path_from_env(pp_backlog_path_raw)
        pp_agent_roster_path = (
            _path_from_env(pp_agent_roster_path_raw)
        )
        pp_board_path = _path_from_env(pp_board_path_raw)

        if not database_path.is_absolute():
            database_path = project_root / database_path
        if not docs_root.is_absolute():
            docs_root = project_root / docs_root
        if not bridge_path.is_absolute():
            bridge_path = project_root / bridge_path
        if github_ssh_key_path is not None and not github_ssh_key_path.is_absolute():
            github_ssh_key_path = project_root / github_ssh_key_path
        if (
            github_ssh_key_path is not None
            and os.name == "nt"
            and not github_ssh_key_path.exists()
            and "run/secrets/github-ssh/" in str(github_ssh_key_path).replace("\\", "/")
        ):
            candidate = (
                project_root.parents[1]
                / "system"
                / "generated-secrets"
                / "github-ssh"
                / github_ssh_key_path.name
            )
            if candidate.exists():
                github_ssh_key_path = candidate
        if pp_project_root is not None and not pp_project_root.is_absolute():
            pp_project_root = project_root / pp_project_root
        if pp_backlog_path is not None and not pp_backlog_path.is_absolute():
            pp_backlog_path = project_root / pp_backlog_path
        if pp_agent_roster_path is not None and not pp_agent_roster_path.is_absolute():
            pp_agent_roster_path = project_root / pp_agent_roster_path
        if pp_board_path is not None and not pp_board_path.is_absolute():
            pp_board_path = project_root / pp_board_path

        return cls(
            project_root=project_root,
            app_env=os.getenv("APP_ENV", "development"),
            app_name=os.getenv("APP_NAME", "Slack Agent Team"),
            app_host=os.getenv("APP_HOST", "127.0.0.1"),
            app_port=int(os.getenv("APP_PORT", "8088")),
            public_base_url=os.getenv("PUBLIC_BASE_URL") or None,
            database_path=database_path,
            docs_root=docs_root,
            allow_insecure_local=_parse_bool(
                os.getenv("ALLOW_INSECURE_LOCAL"), True
            ),
            slack_signing_secret=os.getenv("SLACK_SIGNING_SECRET") or None,
            slack_bot_token=os.getenv("SLACK_BOT_TOKEN") or None,
            slack_default_channel=os.getenv(
                "SLACK_DEFAULT_CHANNEL", "#ai-command-centre"
            ),
            slack_approval_channel=os.getenv(
                "SLACK_APPROVAL_CHANNEL", "#human-approval"
            ),
            openai_api_key=os.getenv("OPENAI_API_KEY") or None,
            openai_model=os.getenv("OPENAI_MODEL", "gpt-5"),
            github_token=os.getenv("GITHUB_TOKEN") or None,
            github_repo=os.getenv("GITHUB_REPO") or None,
            github_issues_enabled=_parse_bool(
                os.getenv("GITHUB_ISSUES_ENABLED"), True
            ),
            github_issue_bridge_enabled=_parse_bool(
                os.getenv("GITHUB_ISSUE_BRIDGE_ENABLED"), False
            ),
            github_ssh_repo=os.getenv("GITHUB_SSH_REPO") or None,
            github_ssh_key_path=github_ssh_key_path,
            github_issue_bridge_path=bridge_path,
            github_default_base_branch=os.getenv(
                "GITHUB_DEFAULT_BASE_BRANCH", "main"
            ),
            notion_token=os.getenv("NOTION_TOKEN") or None,
            notion_database_id=os.getenv("NOTION_DATABASE_ID") or None,
            notion_title_property=os.getenv("NOTION_TITLE_PROPERTY", "Name"),
            notion_status_property=os.getenv("NOTION_STATUS_PROPERTY", "Status"),
            notion_status_property_type=os.getenv(
                "NOTION_STATUS_PROPERTY_TYPE", "select"
            ),
            notion_status_triage=os.getenv("NOTION_STATUS_TRIAGE", "Triage"),
            notion_status_todo=os.getenv("NOTION_STATUS_TODO", "Todo"),
            notion_status_doing=os.getenv("NOTION_STATUS_DOING", "Doing"),
            notion_status_done=os.getenv("NOTION_STATUS_DONE", "Done"),
            pp_project_root=pp_project_root,
            pp_backlog_path=pp_backlog_path,
            pp_agent_roster_path=pp_agent_roster_path,
            pp_board_path=pp_board_path,
        )
