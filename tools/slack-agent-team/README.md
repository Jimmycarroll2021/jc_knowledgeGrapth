# Slack Agent Team MVP

This project is a runnable MVP for a Slack-based AI agent team. It turns Slack into a command surface for specialist agents that can:

- ingest Slack events and slash commands
- route work to Grace, Cursor, Releaser, Backlogger, and governance checks
- persist tasks, approvals, work items, and audit events in SQLite
- post results and approval requests back to Slack
- operate through Codex by default, with optional OpenAI API augmentation
- optionally connect to GitHub for issue and PR preparation
- optionally mirror backlog cards into Notion

## What is implemented

- `GET /healthz`: health endpoint
- `GET /`: operator dashboard
- `GET /tasks`: recent task records
- `GET /approvals`: approval records
- `GET /board`: local Notion-style backlog board grouped by triage/todo/doing/done
- `GET /audit`: audit log records
- `GET /integrations`: redacted Slack/Codex/GitHub/Notion readiness status
- `POST /slack/events`: Slack Events API with URL verification support
- `POST /slack/commands`: slash command endpoint
- `POST /slack/interactions`: approval button handling
- SQLite-backed task state, audit log, approvals, and work items
- Agent orchestrator with least-privilege style dry-run tools by default
- Startup-safe local server using only the Python standard library plus `httpx` and `openai`

## Architecture

```text
Humans
  ->
Slack channels / threads
  ->
Slack Agent Team app
  ->
Orchestrator + agent team
  ->
Grace / Cursor / Releaser / Backlogger
  ->
Tool adapters (Slack, GitHub, Notion, docs, local board)
  ->
SQLite audit and approval store
```

## Directory layout

```text
tools/slack-agent-team/
  .env.example
  .gitignore
  .dockerignore
  Dockerfile
  pyproject.toml
  README.md
  run_dev_server.py
  slack-app-manifest.template.yaml
  scripts/
  src/slack_agent_team/
  tests/
  data/
```

## Supported agents

- `grace`: plans and implements features end to end
- `cursor`: analyzes code, prepares implementation plans, and drafts PR metadata
- `releaser`: prepares release notes, updates changelog copy, and gates deployments
- `backlogger`: analyzes messy Slack requests and creates clean backlog cards
- `governance`: performs policy/risk checks and creates approval holds
- `codex`: prepares implementation plans and PR handoffs from Slack requests
- `gemini`: writes research, option, and tradeoff analysis notes
- `claude`: drafts product specs, decisions, and long-form reasoning memos

## Supported Slack commands

```text
/agent plan
/agent ticket
/agent review
/agent codex
/agent gemini
/agent claude
/agent release
/agent risk
/agent docs
/agent status
/agent stop
```

The server also accepts the legacy command names (`/agent-plan`, `/agent-create-ticket`, `/agent-review-pr`, `/agent-release-summary`, `/agent-risk-check`, `/agent-status`, and `/agent-stop`) for compatibility, but the manifest template uses the workspace's single `/agent` command.

Typical examples:

```text
/agent ticket turn this Slack thread into a clean backlog item
/agent plan feature for admins to approve exports with acceptance criteria
/agent code analyze the auth flow and prepare a PR plan
/agent codex implement the export approval workflow behind tests
/agent gemini compare options for the export approval architecture
/agent claude draft a product memo for the export approval feature
/agent release summarize what changed and prepare deployment approval
```

## Quick start

1. Bootstrap the project:

```powershell
.\scripts\bootstrap.ps1
```

2. Fill in `.env`

To enter the Slack signing secret without putting it in chat or shell history:

```powershell
.\scripts\set-slack-signing-secret.ps1
```

3. Start the dev server:

```powershell
.\scripts\start-dev.ps1
```

4. Open the operator dashboard:

```text
http://127.0.0.1:8088/
```

## Slack setup

Render a real Slack manifest once you know the public HTTPS URL for this service:

```powershell
.\scripts\render-slack-manifest.ps1 -BaseUrl https://your-hostname
```

This creates `slack-app-manifest.rendered.yaml`, which you can import into Slack.

The request URLs resolve to:

```text
https://your-hostname/slack/events
https://your-hostname/slack/commands
https://your-hostname/slack/interactions
```

## Notes on Slack request verification

Slack signs incoming requests with `X-Slack-Signature` and `X-Slack-Request-Timestamp`. This app verifies signatures unless `ALLOW_INSECURE_LOCAL=true`, which is intended only for local development. Source: Slack request signing docs:

- https://api.slack.com/docs/verifying-requests-from-slack
- https://api.slack.com/events/url_verification

## Notes on Codex / OpenAI API integration

This control plane is Codex-operated and does not require `OPENAI_API_KEY`. The environment can still carry the key for API augmentation, but the working path here does not depend on it.

## Tool behavior

The MVP is intentionally conservative:

- backlog work items are always created locally in SQLite on the built-in board
- backlog work items can be mirrored to Notion when `NOTION_TOKEN` and `NOTION_DATABASE_ID` are configured
- backlog work items can also be mirrored to GitHub Issues when credentials are configured
- docs updates are written into `data/docs/`
- GitHub issue creation is live when `GITHUB_TOKEN` and `GITHUB_REPO` are configured; PR/deploy actions remain proposals
- high-risk actions create approval records instead of executing automatically
- integration readiness is exposed on the dashboard and `GET /integrations` without printing secret values

## GitHub integration

If these values are set in `.env`, backlog items will be mirrored into GitHub Issues:

```text
GITHUB_TOKEN=...
GITHUB_REPO=owner/repo
GITHUB_ISSUES_ENABLED=true
```

When no GitHub API token is available, the app can optionally use the SSH issue bridge. This queues issue request JSON files in the repository; a GitHub Actions workflow in that repository creates the actual issue using the repository `GITHUB_TOKEN`. Keep this disabled when GitHub hosted runners are unavailable or billing-blocked.

```text
GITHUB_ISSUE_BRIDGE_ENABLED=false
GITHUB_SSH_REPO=git@github.com:owner/repo.git
GITHUB_SSH_KEY_PATH=/run/secrets/github-ssh/id_ed25519_github_machine
GITHUB_ISSUE_BRIDGE_PATH=./data/github-issue-bridge
```

Cursor still behaves conservatively: it prepares PR proposals and branch metadata, but it does not merge or deploy automatically.

## Notion integration

Backlogger always writes to the local board. If these values are set in `.env`, it also creates a Notion page in the target database:

```text
NOTION_TOKEN=...
NOTION_DATABASE_ID=...
```

The Notion database must have a title property named `Name` and a select property named `Status` with values matching `Triage`, `Todo`, `Doing`, and `Done`.
The database also has to be shared with the Notion integration behind `NOTION_TOKEN`.
For a fresh Notion integration with no shared project yet, leave `NOTION_DATABASE_ID` empty. The app will keep using the local board until a database exists and is shared with the integration.
For an existing Notion database, override the property names and status values:

```text
NOTION_TITLE_PROPERTY=Task name
NOTION_STATUS_PROPERTY=Status
NOTION_STATUS_PROPERTY_TYPE=status
NOTION_STATUS_TRIAGE=Not Started
NOTION_STATUS_TODO=Not Started
NOTION_STATUS_DOING=In Progress
NOTION_STATUS_DONE=Done
```

## PropertyPeek control plane

PropertyPeek mode reuses the same Slack app and integrations, but reads the live project state from:

```text
C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\02 Backlog\backlog.yaml
```

Set or refresh the PropertyPeek wiring:

```powershell
.\scripts\setup-propertypeek-control-plane.ps1 -RebuildContainer
```

Mirror the active PropertyPeek backlog into Notion and check GitHub issue readiness:

```powershell
.\scripts\sync-propertypeek-backlog.ps1
```

Mirror the whole `Master Plan\Agile` folder into Notion:

```powershell
.\scripts\sync-propertypeek-agile-folder-to-notion.ps1
```

Bidirectional Agile folder sync is available through a manifest-backed safety script. It is dry-run by default and writes a report to `data/propertypeek-agile-bidirectional-report.json`.

```powershell
.\scripts\sync-propertypeek-agile-bidirectional.ps1
```

To apply a clean one-sided change, run:

```powershell
.\scripts\sync-propertypeek-agile-bidirectional.ps1 -Apply
```

The bidirectional sync only writes text source files. It skips non-text files such as Excel workbooks and reports conflicts rather than overwriting both sides. Edit Notion inside the `Source Snapshot` code blocks when you want a Notion change to write back to the Agile folder.

From Slack, run a live PropertyPeek handoff smoke:

```text
/agent propertypeek smoke
```

The smoke posts the team conversation in-channel, uses the PropertyPeek roster and backlog, writes Notion cards through the configured database, attempts GitHub issue linkage, and stores a transcript under `data/docs`.

Useful status endpoint:

```text
GET /propertypeek/status
```

## Docker

Build and run with Docker Compose:

```powershell
docker compose up --build
```

The service listens on port `8088`, persists its SQLite state under `./data`, and joins the existing `kg-guacnet` Docker network so the remote-desktop Caddy proxy can route `/slack/*` requests to it while leaving Guacamole on `/`.

## What still needs real credentials

This project is fully built locally, but these account-side steps still require your real service access:

- importing the rendered Slack app manifest into your Slack workspace
- adding the Slack signing secret and bot token to `.env`
- exposing the service on a real HTTPS URL for Slack callbacks
- optionally adding `OPENAI_API_KEY` for API augmentation; not required when operating through Codex
- optionally adding `GITHUB_TOKEN` and `GITHUB_REPO`
- optionally adding `NOTION_TOKEN` and `NOTION_DATABASE_ID`

## Test

Run the built-in tests:

```powershell
python -m unittest discover -s tests -v
```

Run the mock end-to-end project:

```powershell
.\scripts\run-mock-project.ps1
```

This simulates the Slack workflow from intake through Backlogger, Grace, Releaser, approval handling, the local board, Notion, and GitHub Issues. If no Notion database is configured, Notion remains in local-board mode for the run.
