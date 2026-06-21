param(
    [switch]$Apply,
    [switch]$Baseline,
    [switch]$CreateMissingFiles,
    [string]$ReportPath = ""
)

$ErrorActionPreference = "Stop"

$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$script = @'
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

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


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def notion_text(text: str) -> dict[str, Any]:
    return {"type": "text", "text": {"content": text[:2000]}}


def heading(text: str) -> dict[str, Any]:
    return {"object": "block", "type": "heading_2", "heading_2": {"rich_text": [notion_text(text)]}}


def bullet(text: str) -> dict[str, Any]:
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {"rich_text": [notion_text(text)]},
    }


def code_block(text: str, language: str = "plain text") -> dict[str, Any]:
    return {"object": "block", "type": "code", "code": {"language": language, "rich_text": [notion_text(text)]}}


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


def relative_path_from_task_id(task_id: str) -> str | None:
    if not task_id.startswith("pp-agile:") or task_id == "pp-agile:index":
        return None
    return task_id.removeprefix("pp-agile:")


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


def read_text_file(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="replace")


def is_text_source(path: Path) -> bool:
    return path.suffix.lower() in TEXT_SUFFIXES


def source_children(path: Path, agile_root: Path, text: str) -> list[dict[str, Any]]:
    relative_path = str(path.relative_to(agile_root)).replace("\\", "/")
    stat = path.stat()
    children: list[dict[str, Any]] = [
        heading(relative_path),
        bullet(f"Source path: {path}"),
        bullet(f"Last modified: {datetime.fromtimestamp(stat.st_mtime).isoformat()}"),
        bullet(f"Size: {stat.st_size} bytes"),
        bullet(f"Snapshot synced: {datetime.now(timezone.utc).isoformat()}"),
        heading("Source Snapshot"),
    ]
    for chunk in chunks(text):
        children.append(code_block(chunk, language_for(path)))
    return children


def action_for(
    *,
    base_file_hash: str | None,
    base_notion_hash: str | None,
    file_hash: str | None,
    notion_hash: str | None,
) -> str:
    if file_hash is None and notion_hash is None:
        return "missing_both"
    if file_hash is None:
        return "notion_only"
    if notion_hash is None:
        return "notion_missing"
    if base_file_hash is None or base_notion_hash is None:
        return "baseline" if file_hash == notion_hash else "needs_baseline"

    file_changed = file_hash != base_file_hash
    notion_changed = notion_hash != base_notion_hash
    if not file_changed and not notion_changed:
        return "unchanged"
    if file_hash == notion_hash:
        return "refresh_baseline"
    if file_changed and not notion_changed:
        return "push_file_to_notion"
    if notion_changed and not file_changed:
        return "pull_notion_to_file"
    return "conflict"


class NotionClient:
    def __init__(self, settings: Settings) -> None:
        if not settings.notion_token or not settings.notion_database_id:
            raise SystemExit("NOTION_TOKEN and NOTION_DATABASE_ID are required.")
        self.settings = settings
        self.client = httpx.Client(
            timeout=30.0,
            headers={
                "Authorization": f"Bearer {settings.notion_token}",
                "Content-Type": "application/json",
                "Notion-Version": "2022-06-28",
            },
        )

    def close(self) -> None:
        self.client.close()

    def query_all_pages(self) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        cursor: str | None = None
        while True:
            payload: dict[str, Any] = {"page_size": 100}
            if cursor:
                payload["start_cursor"] = cursor
            response = self.client.post(
                f"https://api.notion.com/v1/databases/{self.settings.notion_database_id}/query",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            results.extend(data.get("results", []))
            cursor = data.get("next_cursor")
            if not cursor:
                return results

    def agile_pages(self) -> dict[str, dict[str, Any]]:
        pages: dict[str, dict[str, Any]] = {}
        for page in self.query_all_pages():
            task_id = rich_text_property(page, "Task ID")
            relative_path = relative_path_from_task_id(task_id)
            if relative_path:
                pages[relative_path] = page
        return pages

    def page_children(self, page_id: str) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        cursor: str | None = None
        while True:
            params: dict[str, Any] = {"page_size": 100}
            if cursor:
                params["start_cursor"] = cursor
            response = self.client.get(
                f"https://api.notion.com/v1/blocks/{page_id}/children",
                params=params,
            )
            response.raise_for_status()
            data = response.json()
            results.extend(data.get("results", []))
            cursor = data.get("next_cursor")
            if not cursor:
                return results

    def snapshot_text(self, page_id: str) -> str:
        blocks = self.page_children(page_id)
        in_snapshot = False
        parts: list[str] = []
        for block in blocks:
            block_type = block.get("type")
            if block_type == "heading_2":
                text = block_text(block.get("heading_2", {}).get("rich_text", []))
                if text.strip().lower() == "source snapshot":
                    in_snapshot = True
                    continue
                if in_snapshot:
                    break
            if in_snapshot and block_type == "code":
                parts.append(block_text(block.get("code", {}).get("rich_text", [])))
        return "".join(parts)

    def upsert_page(self, *, path: Path, agile_root: Path, relative_path: str, text: str, page: dict[str, Any] | None) -> dict[str, Any]:
        properties = self.properties(relative_path, text)
        children = source_children(path, agile_root, text)
        if page:
            page_id = page["id"]
            response = self.client.patch(
                f"https://api.notion.com/v1/pages/{page_id}",
                json={"properties": properties},
            )
            response.raise_for_status()
            self.replace_children(page_id, children)
            updated = response.json()
            return {"page_id": page_id, "url": updated.get("url")}

        response = self.client.post(
            "https://api.notion.com/v1/pages",
            json={
                "parent": {"database_id": self.settings.notion_database_id},
                "properties": properties,
                "children": children[:100],
            },
        )
        response.raise_for_status()
        created = response.json()
        if len(children) > 100:
            self.append_children(created["id"], children[100:])
        return {"page_id": created["id"], "url": created.get("url")}

    def properties(self, relative_path: str, text: str) -> dict[str, Any]:
        status_type = self.settings.notion_status_property_type.lower()
        if status_type not in {"select", "status"}:
            status_type = "select"
        return {
            self.settings.notion_title_property: {"title": [notion_text(title_for(relative_path))]},
            self.settings.notion_status_property: {status_type: {"name": status_for(relative_path, text)}},
            "Task ID": {"rich_text": [notion_text(stable_task_id(relative_path))]},
            "Source Thread": {"rich_text": [notion_text(relative_path)]},
            "Agent": {"select": {"name": "PropertyPeek"}},
        }

    def replace_children(self, page_id: str, children: list[dict[str, Any]]) -> None:
        for block in self.page_children(page_id):
            response = self.client.delete(f"https://api.notion.com/v1/blocks/{block['id']}")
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


def block_text(rich_text: list[dict[str, Any]]) -> str:
    return "".join(item.get("plain_text", "") for item in rich_text)


def rich_text_property(page: dict[str, Any], name: str) -> str:
    prop = page.get("properties", {}).get(name, {})
    if prop.get("type") != "rich_text":
        return ""
    return block_text(prop.get("rich_text", []))


def load_manifest(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"version": 1, "items": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def save_manifest(path: Path, manifest: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    manifest["version"] = 1
    manifest["updated_at"] = datetime.now(timezone.utc).isoformat()
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    project_root = Path(sys.argv[1])
    apply = sys.argv[2].lower() == "true"
    baseline = sys.argv[3].lower() == "true"
    create_missing_files = sys.argv[4].lower() == "true"
    report_arg = sys.argv[5] if len(sys.argv) > 5 else "__default__"
    report_path = (
        Path(report_arg)
        if report_arg and report_arg != "__default__"
        else project_root / "data" / "propertypeek-agile-bidirectional-report.json"
    )

    settings = Settings.from_env(project_root)
    agile_root = settings.pp_project_root / "Master Plan" / "Agile"
    manifest_path = project_root / "data" / "propertypeek-agile-notion-manifest.json"
    manifest = load_manifest(manifest_path)
    items: dict[str, Any] = manifest.setdefault("items", {})

    files = {
        str(path.relative_to(agile_root)).replace("\\", "/"): path
        for path in agile_root.rglob("*")
        if path.is_file()
    }

    notion = NotionClient(settings)
    results: list[dict[str, Any]] = []
    wrote = False
    try:
        pages = notion.agile_pages()
        all_paths = sorted(set(files) | set(pages))
        for relative_path in all_paths:
            path = files.get(relative_path)
            page = pages.get(relative_path)
            text_sync = bool(path and is_text_source(path))
            base = items.get(relative_path, {})

            file_text: str | None = None
            file_hash: str | None = None
            if path and text_sync:
                file_text = read_text_file(path)
                file_hash = sha256_text(file_text)

            notion_text_value: str | None = None
            notion_hash: str | None = None
            if page and text_sync:
                notion_text_value = notion.snapshot_text(page["id"])
                notion_hash = sha256_text(notion_text_value)

            if not text_sync:
                action = "skipped_non_text" if path else "notion_only_non_text"
            else:
                action = action_for(
                    base_file_hash=base.get("file_sha256"),
                    base_notion_hash=base.get("notion_sha256"),
                    file_hash=file_hash,
                    notion_hash=notion_hash,
                )

            applied = False
            error: str | None = None
            try:
                if baseline and text_sync and file_hash and notion_hash:
                    if file_hash == notion_hash:
                        action = "baseline"
                        applied = True
                    elif not base:
                        action = "baseline_conflict"
                elif apply and action == "push_file_to_notion" and path and file_text is not None:
                    page_info = notion.upsert_page(
                        path=path,
                        agile_root=agile_root,
                        relative_path=relative_path,
                        text=file_text,
                        page=page,
                    )
                    page = {"id": page_info["page_id"], "url": page_info.get("url")}
                    notion_hash = file_hash
                    applied = True
                    wrote = True
                elif apply and action == "notion_missing" and path and file_text is not None:
                    page_info = notion.upsert_page(
                        path=path,
                        agile_root=agile_root,
                        relative_path=relative_path,
                        text=file_text,
                        page=None,
                    )
                    page = {"id": page_info["page_id"], "url": page_info.get("url")}
                    notion_hash = file_hash
                    applied = True
                    wrote = True
                elif apply and action == "pull_notion_to_file" and path and notion_text_value is not None:
                    path.write_text(notion_text_value, encoding="utf-8")
                    file_text = read_text_file(path)
                    file_hash = sha256_text(file_text)
                    applied = True
                    wrote = True
                elif apply and action == "notion_only" and create_missing_files and page and notion_text_value is not None:
                    target = agile_root / relative_path
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(notion_text_value, encoding="utf-8")
                    path = target
                    file_text = read_text_file(target)
                    file_hash = sha256_text(file_text)
                    applied = True
                    wrote = True
            except Exception as exc:  # noqa: BLE001
                error = str(exc)[:800]

            if text_sync and file_hash and (notion_hash or action in {"notion_missing", "push_file_to_notion"}):
                if action in {"unchanged", "refresh_baseline", "baseline"} or applied:
                    items[relative_path] = {
                        "file_sha256": file_hash,
                        "notion_sha256": notion_hash or file_hash,
                        "page_id": page.get("id") if page else base.get("page_id"),
                        "url": page.get("url") if page else base.get("url"),
                        "text_sync": True,
                    }
            elif path and not text_sync:
                items[relative_path] = {
                    "file_sha256": None,
                    "notion_sha256": None,
                    "page_id": page.get("id") if page else base.get("page_id"),
                    "url": page.get("url") if page else base.get("url"),
                    "text_sync": False,
                }

            results.append(
                {
                    "relative_path": relative_path,
                    "action": action,
                    "applied": applied,
                    "error": error,
                    "has_file": path is not None,
                    "has_notion_page": page is not None,
                    "text_sync": text_sync,
                    "page_url": page.get("url") if page else base.get("url"),
                }
            )
    finally:
        notion.close()

    if apply or baseline or wrote:
        save_manifest(manifest_path, manifest)

    summary: dict[str, Any] = {
        "mode": "baseline" if baseline else "apply" if apply else "dry_run",
        "baseline": baseline,
        "agile_root": str(agile_root),
        "manifest_path": str(manifest_path),
        "report_path": str(report_path),
        "counts": {},
        "results": results,
    }
    for item in results:
        summary["counts"][item["action"]] = summary["counts"].get(item["action"], 0) + 1

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "results"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
'@

Push-Location $ProjectRoot
try {
    $env:PYTHONPATH = (Join-Path $ProjectRoot "src")
    $reportArg = if ($ReportPath) { $ReportPath } else { "__default__" }
    $script | python - $ProjectRoot $Apply.IsPresent $Baseline.IsPresent $CreateMissingFiles.IsPresent $reportArg
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
finally {
    Pop-Location
}
