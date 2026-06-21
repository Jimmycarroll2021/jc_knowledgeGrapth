from __future__ import annotations

import shutil
import sys
import unittest
import uuid
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from slack_agent_team.orchestrator import Orchestrator
from slack_agent_team.schemas import IncomingRequest
from slack_agent_team.schemas import WorkItemStatus
from slack_agent_team.settings import Settings
from slack_agent_team.slack_support import SlackApiClient
from slack_agent_team.storage import Storage


class OrchestratorTests(unittest.TestCase):
    def setUp(self) -> None:
        test_root = PROJECT_ROOT / "data" / "test-runs"
        test_root.mkdir(parents=True, exist_ok=True)
        self.temp_dir = test_root / f"orchestrator-{uuid.uuid4().hex}"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        root = self.temp_dir
        self.settings = Settings(
            project_root=root,
            app_env="test",
            allow_insecure_local=True,
            database_path=root / "agent_team.db",
            docs_root=root / "docs",
        )
        self.storage = Storage(self.settings.database_path)
        self.orchestrator = Orchestrator(
            settings=self.settings,
            storage=self.storage,
            slack_client=SlackApiClient(self.settings),
        )

    def tearDown(self) -> None:
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_backlog_request_creates_work_item(self) -> None:
        request = IncomingRequest(
            source="command",
            channel_id="C123",
            user_id="U123",
            text="Create a backlog ticket for adding SSO login for external users.",
            thread_ts=None,
            command="/agent-create-ticket",
        )
        response = self.orchestrator.handle_request(request)
        self.assertIn("Created backlog item", response["text"])
        tasks = self.storage.list_tasks()
        self.assertEqual(len(tasks), 1)
        work_items = self.storage.list_work_items_for_task(tasks[0].task_id)
        self.assertEqual(len(work_items), 1)
        self.assertIn("SSO", work_items[0].title.upper())
        task_events = self.storage.list_audit_events(tasks[0].task_id)
        complete_event = next(event for event in task_events if event["action"] == "complete_task")
        github_actions = [
            action
            for action in complete_event["details"]["actions"]
            if action["action_type"] == "create_issue"
        ]
        self.assertEqual(len(github_actions), 1)
        self.assertEqual(github_actions[0]["payload"]["mode"], "dry-run")

    def test_single_agent_command_routes_to_backlogger(self) -> None:
        request = IncomingRequest(
            source="command",
            channel_id="C123",
            user_id="U123",
            text="ticket turn this messy Slack thread into a clean SSO backlog item",
            thread_ts=None,
            command="/agent",
        )
        response = self.orchestrator.handle_request(request)
        self.assertIn("*Agent:* `backlogger`", response["text"])
        tasks = self.storage.list_tasks()
        work_items = self.storage.list_work_items_for_task(tasks[0].task_id)
        self.assertEqual(work_items[0].status, WorkItemStatus.TRIAGE)

    def test_single_agent_command_routes_to_grace(self) -> None:
        request = IncomingRequest(
            source="command",
            channel_id="C123",
            user_id="U123",
            text=(
                "plan feature for admins to approve exports with acceptance "
                "criteria covering audit logging"
            ),
            thread_ts=None,
            command="/agent",
        )
        response = self.orchestrator.handle_request(request)
        self.assertIn("*Agent:* `grace`", response["text"])
        tasks = self.storage.list_tasks()
        work_items = self.storage.list_work_items_for_task(tasks[0].task_id)
        self.assertEqual(work_items[0].status, WorkItemStatus.TODO)

    def test_release_request_creates_pending_approval(self) -> None:
        request = IncomingRequest(
            source="command",
            channel_id="C123",
            user_id="U123",
            text="Prepare release notes and deploy to production.",
            thread_ts=None,
            command="/agent-release-summary",
        )
        response = self.orchestrator.handle_request(request)
        self.assertIn("Approvals requested", response["text"])
        tasks = self.storage.list_tasks()
        self.assertEqual(tasks[0].assigned_agent, "releaser")
        events = self.storage.list_audit_events(tasks[0].task_id)
        self.assertTrue(any(event["action"] == "request_approval" for event in events))

    def test_single_agent_command_routes_to_codex(self) -> None:
        request = IncomingRequest(
            source="command",
            channel_id="C123",
            user_id="U123",
            text="codex implement the export approval workflow behind focused tests",
            thread_ts=None,
            command="/agent",
        )
        response = self.orchestrator.handle_request(request)
        self.assertIn("*Agent:* `codex`", response["text"])
        tasks = self.storage.list_tasks()
        events = self.storage.list_audit_events(tasks[0].task_id)
        complete_event = next(event for event in events if event["action"] == "complete_task")
        pr_actions = [
            action
            for action in complete_event["details"]["actions"]
            if action["action_type"] == "prepare_pull_request"
        ]
        self.assertEqual(len(pr_actions), 1)

    def test_single_agent_command_routes_to_gemini(self) -> None:
        request = IncomingRequest(
            source="command",
            channel_id="C123",
            user_id="U123",
            text="gemini compare options for Slack to GitHub issue routing",
            thread_ts=None,
            command="/agent",
        )
        response = self.orchestrator.handle_request(request)
        self.assertIn("*Agent:* `gemini`", response["text"])
        tasks = self.storage.list_tasks()
        events = self.storage.list_audit_events(tasks[0].task_id)
        complete_event = next(event for event in events if event["action"] == "complete_task")
        note_actions = [
            action
            for action in complete_event["details"]["actions"]
            if action["action_type"] == "write_analysis"
        ]
        self.assertEqual(len(note_actions), 1)
        self.assertTrue(Path(note_actions[0]["payload"]["note_path"]).exists())

    def test_single_agent_command_routes_to_claude(self) -> None:
        request = IncomingRequest(
            source="command",
            channel_id="C123",
            user_id="U123",
            text="claude draft a product memo for export approvals",
            thread_ts=None,
            command="/agent",
        )
        response = self.orchestrator.handle_request(request)
        self.assertIn("*Agent:* `claude`", response["text"])
        tasks = self.storage.list_tasks()
        self.assertEqual(tasks[0].assigned_agent, "claude")

    def test_route_does_not_match_pr_inside_product(self) -> None:
        request = IncomingRequest(
            source="command",
            channel_id="C123",
            user_id="U123",
            text="draft a product memo for export approvals",
            thread_ts=None,
            command="/agent",
        )
        response = self.orchestrator.handle_request(request)
        self.assertNotIn("*Agent:* `cursor`", response["text"])


if __name__ == "__main__":
    unittest.main()
