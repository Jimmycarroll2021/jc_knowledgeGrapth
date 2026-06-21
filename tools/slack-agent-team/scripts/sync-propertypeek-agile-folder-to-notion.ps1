param(
    [int]$MaxCharsPerFile = 0
)

$ErrorActionPreference = "Stop"

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$script = @'
from __future__ import annotations

import json
import mimetypes
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

from slack_agent_team.propertypeek import dumps, load_propertypeek_context
from slack_agent_team.settings import Settings


TEXT_SUFFIXES = {
    ".md",
    ".yaml",
    ".yml",
    ".txt",
    ".py",
    ".json",
    ".csv",
    ".sql",
}


def notion_text(text: str) -> dict[str, Any]:
    return {"type": "text", "text": {"content": text[:2000]}}


def paragraph(text: str) -> dict[str, Any]:
    return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [notion_text(text)]}}


def heading(text: str) -> dict[str, Any]:
    return {
        "object": "block",
        "type": "heading_2",
        "heading_2": {"rich_text": [notion_text(text)]},
    }


def bullet(text: str) -> dict[str, Any]:
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {"rich_text": [notion_text(text)]},
    }


def code_block(text: str, language: str = "plain text") -> dict[str, Any]:
    return {
        "object": "block",
        "type": "code",
        "code": {"language": language, "rich_text": [notion_text(text)]},
    }


def chunks(text: str, size: int = 1900) -> list[str]:
    return [text[index : index + size] for index in range(0, len(text), size)] or [""]


def language_for(path: Path) -> str:
    return {
        ".md": "markdown",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".py": "python",
        ".json": "json",
        ".csv": "csv",
        ".sql": "sql",
    }.get(path.suffix.lower(), "plain text")


def stable_task_id(relative_path: str) -> str:
    return "pp-agile:" + relative_path.replace("\\", "/")


def title_for(relative_path: str) -> str:
    return f"[PP Agile] {relative_path.replace('\\', '/')}"


def status_for(relative_path: str, text: str) -> str:
    lower_path = relative_path.lower().replace("\\", "/")
    lower_text = text[:4000].lower()
    if "done" in Path(relative_path).stem.lower() or "/done" in lower_path:
        return "Done"
    if "/05 adrs/" in lower_path and "accepted" in lower_text:
        return "Done"
    if "awp-004" in lower_path or "03 board/" in lower_path or "02 backlog/" in lower_path:
        return "Doing"
    if "deferred" in lower_path or "impediments" in lower_path:
        return "Todo"
    return "Triage"


def read_source(path: Path, max_chars: int) -> tuple[str, bool]:
    if path.suffix.lower() not in TEXT_SUFFIXES:
        mime = mimetypes.guess_type(path.name)[0] or "binary"
        return f"Binary or non-text source file. MIME: {mime}. Keep canonical source at {path}.", False
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        text = path.read_text(encoding="utf-8", errors="replace")
    if max_chars and len(text) > max_chars:
        return text[:max_chars] + f"\n\n[TRUNCATED IN NOTION SNAPSHOT: {len(text) - max_chars} characters remain in source file.]", True
    return text, False


class NotionAgileSync:
    def __init__(self, settings: Settings) -> None:
        if not settings.notion_token or not settings.notion_database_id:
            raise SystemExit("NOTION_TOKEN and NOTION_DATABASE_ID are required.")
        self.settings = settings
        self.headers = {
            "Authorization": f"Bearer {settings.notion_token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28",
        }
        self.client = httpx.Client(timeout=30.0, headers=self.headers)

    def close(self) -> None:
        self.client.close()

    def upsert_page(
        self,
        *,
        title: str,
        task_id: str,
        status: str,
        source_thread: str,
        children: list[dict[str, Any]],
    ) -> dict[str, Any]:
        existing = self.find_by_task_id(task_id)
        properties = self.properties(title, task_id, status, source_thread)
        if existing:
            response = self.client.patch(
                f"https://api.notion.com/v1/pages/{existing['id']}",
                json={"properties": properties},
            )
            response.raise_for_status()
            page = response.json()
            self.replace_children(page["id"], children)
            return {"mode": "updated", "page_id": page["id"], "url": page.get("url")}

        response = self.client.post(
            "https://api.notion.com/v1/pages",
            json={
                "parent": {"database_id": self.settings.notion_database_id},
                "properties": properties,
                "children": children[:100],
            },
        )
        response.raise_for_status()
        page = response.json()
        if len(children) > 100:
            self.append_children(page["id"], children[100:])
        return {"mode": "created", "page_id": page["id"], "url": page.get("url")}

    def properties(
        self, title: str, task_id: str, status: str, source_thread: str
    ) -> dict[str, Any]:
        status_type = self.settings.notion_status_property_type.lower()
        if status_type not in {"select", "status"}:
            status_type = "select"
        return {
            self.settings.notion_title_property: {"title": [notion_text(title)]},
            self.settings.notion_status_property: {status_type: {"name": status}},
            "Task ID": {"rich_text": [notion_text(task_id)]},
            "Source Thread": {"rich_text": [notion_text(source_thread)]},
            "Agent": {"select": {"name": "PropertyPeek"}},
        }

    def find_by_task_id(self, task_id: str) -> dict[str, Any] | None:
        payload = {
            "filter": {"property": "Task ID", "rich_text": {"equals": task_id}},
            "page_size": 1,
        }
        response = self.client.post(
            f"https://api.notion.com/v1/databases/{self.settings.notion_database_id}/query",
            json=payload,
        )
        response.raise_for_status()
        results = response.json().get("results", [])
        return results[0] if results else None

    def replace_children(self, page_id: str, children: list[dict[str, Any]]) -> None:
        cursor: str | None = None
        block_ids: list[str] = []
        while True:
            params = {"page_size": 100}
            if cursor:
                params["start_cursor"] = cursor
            response = self.client.get(
                f"https://api.notion.com/v1/blocks/{page_id}/children",
                params=params,
            )
            response.raise_for_status()
            payload = response.json()
            block_ids.extend(block["id"] for block in payload.get("results", []))
            cursor = payload.get("next_cursor")
            if not cursor:
                break
        for block_id in block_ids:
            response = self.client.delete(f"https://api.notion.com/v1/blocks/{block_id}")
            response.raise_for_status()
            time.sleep(0.05)
        self.append_children(page_id, children)

    def append_children(self, page_id: str, children: list[dict[str, Any]]) -> None:
        for index in range(0, len(children), 100):
            response = self.client.patch(
                f"https://api.notion.com/v1/blocks/{page_id}/children",
                json={"children": children[index : index + 100]},
            )
            response.raise_for_status()
            time.sleep(0.25)


def file_children(path: Path, agile_root: Path, max_chars: int) -> tuple[list[dict[str, Any]], str]:
    relative_path = str(path.relative_to(agile_root))
    text, truncated = read_source(path, max_chars)
    stat = path.stat()
    children: list[dict[str, Any]] = [
        heading(relative_path.replace("\\", "/")),
        bullet(f"Source path: {path}"),
        bullet(f"Last modified: {datetime.fromtimestamp(stat.st_mtime).isoformat()}"),
        bullet(f"Size: {stat.st_size} bytes"),
        bullet(f"Snapshot synced: {datetime.now(timezone.utc).isoformat()}"),
    ]
    if truncated:
        children.append(bullet("This Notion snapshot is truncated; the source file remains canonical."))
    children.append(heading("Source Snapshot"))
    for chunk in chunks(text):
        children.append(code_block(chunk, language_for(path)))
    return children, text


def index_children(
    *,
    agile_root: Path,
    files: list[Path],
    synced: list[dict[str, Any]],
    settings: Settings,
) -> list[dict[str, Any]]:
    context = load_propertypeek_context(settings)
    summary = context.summary()
    status_counts = ", ".join(
        f"{name}: {count}" for name, count in sorted(summary["status_counts"].items())
    )
    folder_counts: dict[str, int] = {}
    for path in files:
        rel = path.relative_to(agile_root).parts
        folder_counts[rel[0] if len(rel) > 1 else "root"] = folder_counts.get(
            rel[0] if len(rel) > 1 else "root", 0
        ) + 1

    children: list[dict[str, Any]] = [
        heading("PropertyPeek Agile Control Surface"),
        bullet(f"Agile source root: {agile_root}"),
        bullet(f"Backlog stories: {len(context.stories)}"),
        bullet(f"Active milestone: {context.active_milestone}"),
        bullet(f"M0 status: {context.m0_status}"),
        bullet(f"Backlog status counts: {status_counts}"),
        bullet(f"Ready/unblocked story ids: {', '.join(summary['unblocked_story_ids']) or 'none'}"),
    ]
    if context.board_only_story_ids:
        children.append(
            bullet(
                "Board-only story ids needing backlog.yaml reconciliation: "
                + ", ".join(context.board_only_story_ids)
            )
        )
    children.append(heading("Folder Coverage"))
    for folder, count in sorted(folder_counts.items()):
        children.append(bullet(f"{folder}: {count} file(s) synced"))
    children.append(heading("Synced Agile Pages"))
    for item in synced:
        children.append(
            bullet(
                f"{item['relative_path']} -> {item['status']} -> {item.get('url') or item.get('page_id')}"
            )
        )
    return children


def main() -> None:
    project_root = Path(sys.argv[1])
    max_chars = int(sys.argv[2])
    settings = Settings.from_env(project_root)
    agile_root = settings.pp_project_root / "Master Plan" / "Agile"
    if not agile_root.exists():
        raise SystemExit(f"Agile folder not found: {agile_root}")

    files = sorted(path for path in agile_root.rglob("*") if path.is_file())
    sync = NotionAgileSync(settings)
    synced: list[dict[str, Any]] = []
    try:
        for path in files:
            relative_path = str(path.relative_to(agile_root)).replace("\\", "/")
            children, text = file_children(path, agile_root, max_chars)
            result = sync.upsert_page(
                title=title_for(relative_path),
                task_id=stable_task_id(relative_path),
                status=status_for(relative_path, text),
                source_thread=relative_path,
                children=children,
            )
            result.update({"relative_path": relative_path, "status": status_for(relative_path, text)})
            synced.append(result)
            time.sleep(0.15)

        index_result = sync.upsert_page(
            title="[PP Agile] INDEX - PropertyPeek Agile Control Surface",
            task_id="pp-agile:index",
            status="Doing",
            source_thread=str(agile_root),
            children=index_children(
                agile_root=agile_root,
                files=files,
                synced=synced,
                settings=settings,
            ),
        )
    finally:
        sync.close()

    print(
        dumps(
            {
                "agile_root": str(agile_root),
                "file_count": len(files),
                "synced_count": len(synced),
                "index": index_result,
                "created": sum(1 for item in synced if item["mode"] == "created"),
                "updated": sum(1 for item in synced if item["mode"] == "updated"),
                "pages": synced,
            }
        )
    )


if __name__ == "__main__":
    main()
'@

Push-Location $ProjectRoot
try {
    $env:PYTHONPATH = (Join-Path $ProjectRoot "src")
    $script | python - $ProjectRoot $MaxCharsPerFile
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
finally {
    Pop-Location
}
