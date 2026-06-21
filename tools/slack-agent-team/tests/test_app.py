from __future__ import annotations

import io
import json
import shutil
import sys
import unittest
import uuid
from pathlib import Path
from wsgiref.util import setup_testing_defaults

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from slack_agent_team.app import create_app
from slack_agent_team.settings import Settings


def invoke_app(app, method: str, path: str, body: bytes = b"", headers: dict[str, str] | None = None):
    environ: dict[str, object] = {}
    setup_testing_defaults(environ)
    environ["REQUEST_METHOD"] = method
    environ["PATH_INFO"] = path
    environ["CONTENT_LENGTH"] = str(len(body))
    environ["wsgi.input"] = io.BytesIO(body)
    if headers:
        for key, value in headers.items():
            environ[key] = value
    captured: dict[str, object] = {}

    def start_response(status, response_headers):
        captured["status"] = status
        captured["headers"] = response_headers

    response_body = b"".join(app(environ, start_response))
    captured["body"] = response_body
    return captured


class AppTests(unittest.TestCase):
    def setUp(self) -> None:
        test_root = PROJECT_ROOT / "data" / "test-runs"
        test_root.mkdir(parents=True, exist_ok=True)
        self.temp_dir = test_root / f"app-{uuid.uuid4().hex}"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        root = self.temp_dir
        settings = Settings(
            project_root=root,
            app_env="test",
            allow_insecure_local=True,
            database_path=root / "agent_team.db",
            docs_root=root / "docs",
        )
        self.app = create_app(settings)

    def tearDown(self) -> None:
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_healthz(self) -> None:
        response = invoke_app(self.app, "GET", "/healthz")
        self.assertTrue(str(response["status"]).startswith("200"))
        payload = json.loads(response["body"].decode("utf-8"))
        self.assertEqual(payload["status"], "ok")

    def test_dashboard_root(self) -> None:
        response = invoke_app(self.app, "GET", "/")
        self.assertTrue(str(response["status"]).startswith("200"))
        body = response["body"].decode("utf-8")
        self.assertIn("Slack Agent Team", body)
        self.assertIn("Operator Dashboard", body)
        self.assertIn("Integration Readiness", body)

    def test_url_verification(self) -> None:
        body = json.dumps(
            {
                "type": "url_verification",
                "challenge": "abc123",
            }
        ).encode("utf-8")
        response = invoke_app(self.app, "POST", "/slack/events", body)
        self.assertTrue(str(response["status"]).startswith("200"))
        payload = json.loads(response["body"].decode("utf-8"))
        self.assertEqual(payload["challenge"], "abc123")

    def test_slack_message_subtypes_are_ignored(self) -> None:
        body = json.dumps(
            {
                "type": "event_callback",
                "event": {
                    "type": "message",
                    "subtype": "channel_join",
                    "channel": "C123",
                    "user": "U123",
                    "text": "<@U123> has joined the channel",
                    "ts": "123.456",
                },
            }
        ).encode("utf-8")
        response = invoke_app(self.app, "POST", "/slack/events", body)
        self.assertTrue(str(response["status"]).startswith("200"))

        tasks_response = invoke_app(self.app, "GET", "/tasks")
        payload = json.loads(tasks_response["body"].decode("utf-8"))
        self.assertEqual(payload["tasks"], [])

    def test_slack_bot_messages_are_ignored(self) -> None:
        body = json.dumps(
            {
                "type": "event_callback",
                "event": {
                    "type": "message",
                    "bot_id": "B123",
                    "channel": "C123",
                    "text": "PropertyPeek live team smoke completed.",
                    "ts": "123.456",
                },
            }
        ).encode("utf-8")
        response = invoke_app(self.app, "POST", "/slack/events", body)
        self.assertTrue(str(response["status"]).startswith("200"))

        tasks_response = invoke_app(self.app, "GET", "/tasks")
        payload = json.loads(tasks_response["body"].decode("utf-8"))
        self.assertEqual(payload["tasks"], [])

    def test_approvals_endpoint(self) -> None:
        response = invoke_app(self.app, "GET", "/approvals")
        self.assertTrue(str(response["status"]).startswith("200"))
        payload = json.loads(response["body"].decode("utf-8"))
        self.assertEqual(payload["approvals"], [])

    def test_board_endpoint(self) -> None:
        response = invoke_app(self.app, "GET", "/board")
        self.assertTrue(str(response["status"]).startswith("200"))
        payload = json.loads(response["body"].decode("utf-8"))
        self.assertEqual(sorted(payload["board"].keys()), ["doing", "done", "todo", "triage"])

    def test_integrations_endpoint(self) -> None:
        response = invoke_app(self.app, "GET", "/integrations")
        self.assertTrue(str(response["status"]).startswith("200"))
        body = response["body"].decode("utf-8")
        payload = json.loads(body)
        statuses = {item["id"]: item for item in payload["integrations"]}
        self.assertEqual(statuses["slack"]["status"], "dry_run")
        self.assertEqual(statuses["codex"]["status"], "ready")
        self.assertIn("Codex-operated", statuses["codex"]["summary"])
        self.assertEqual(statuses["github"]["status"], "dry_run")
        self.assertEqual(statuses["notion"]["status"], "dry_run")
        self.assertNotIn("replace-me", body)

    def test_integrations_endpoint_reports_configured_targets(self) -> None:
        key_path = self.temp_dir / "github-key"
        key_path.write_text("not-a-real-key", encoding="utf-8")
        settings = Settings(
            project_root=self.temp_dir,
            app_env="test",
            allow_insecure_local=True,
            database_path=self.temp_dir / "targeted.db",
            docs_root=self.temp_dir / "targeted-docs",
            github_repo="Jimmycarroll2021/CADL",
            github_issue_bridge_enabled=True,
            github_ssh_repo="git@github.com:Jimmycarroll2021/CADL.git",
            github_ssh_key_path=key_path,
            notion_database_id="25a7cb440176810f9ba4e94e82b170b5",
        )
        app = create_app(settings)
        response = invoke_app(app, "GET", "/integrations")
        payload = json.loads(response["body"].decode("utf-8"))
        statuses = {item["id"]: item for item in payload["integrations"]}
        self.assertEqual(statuses["github"]["status"], "ready")
        self.assertIn("queued over SSH", statuses["github"]["summary"])
        self.assertIn("Database target is configured", statuses["notion"]["summary"])

    def test_integrations_endpoint_reports_notion_token_configured(self) -> None:
        settings = Settings(
            project_root=self.temp_dir,
            app_env="test",
            allow_insecure_local=True,
            database_path=self.temp_dir / "tokened.db",
            docs_root=self.temp_dir / "tokened-docs",
            notion_token="secret-token",
            notion_database_id="25a7cb440176810f9ba4e94e82b170b5",
        )
        app = create_app(settings)
        response = invoke_app(app, "GET", "/integrations")
        body = response["body"].decode("utf-8")
        payload = json.loads(body)
        statuses = {item["id"]: item for item in payload["integrations"]}
        self.assertEqual(statuses["notion"]["status"], "ready")
        self.assertIn("mirrored into the configured Notion database", statuses["notion"]["summary"])
        self.assertNotIn("secret-token", body)


if __name__ == "__main__":
    unittest.main()
