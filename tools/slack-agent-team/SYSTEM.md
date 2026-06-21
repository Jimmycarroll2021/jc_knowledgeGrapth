# Slack Agent Team — System Documentation

Inspired by Henrik Kniberg's agent loop diagram: humans bring messy work through Slack; agents turn it into scoped cards, code plans, release notes, and approvals — with Notion and GitHub as the paper trail.

---

## Architecture Overview

```
Human
  │  /agent <verb> <text>   (slash command)
  │  @bot <text>            (app mention / message event)
  ▼
Slack  ──────────────────────────────────────────────────────────
  │  POST /slack/commands
  │  POST /slack/events
  │  POST /slack/interactions  (approval button clicks)
  ▼
SlackAgentTeamApp  (WSGI, port 8088)
  │  verify Slack signature (HMAC-SHA256)
  ▼
Orchestrator
  │  1. RequestRouter → pick agent (keyword map → heuristic → LLM fallback)
  │  2. Storage.create_task()
  │  3. AgentRegistry.run(agent_name, request, task)
  │  4. Storage.update_task() + log_event()
  │  5. create approvals if needed → post to #human-approval
  │  6. compose Slack response
  ▼
Agent  (runs synchronously inside the request thread)
  │  calls Tools
  ▼
Tools
  ├── LocalBacklogTool  → SQLite work_items
  ├── NotionTool        → Notion API /v1/pages
  ├── GitHubTool        → GitHub API /repos/:owner/:repo/issues
  └── DocsTool          → local markdown files in data/docs/
  ▼
Storage (SQLite: data/agent_team.db)
  ├── tasks
  ├── work_items
  ├── approvals
  └── audit_events
```

---

## Entry Points

| Route | Method | What happens |
|---|---|---|
| `/` | GET | HTML operator dashboard |
| `/healthz` | GET | `{"status": "ok"}` |
| `/tasks` | GET | All task records |
| `/approvals` | GET | All approval records |
| `/board` | GET | Work items grouped by Triage/Todo/Doing/Done |
| `/audit` | GET | Full audit event log |
| `/integrations` | GET | Slack/Notion/GitHub readiness (no secrets shown) |
| `/propertypeek/status` | GET | Live PropertyPeek backlog state |
| `/slack/events` | POST | Slack Events API (app_mention, message) |
| `/slack/commands` | POST | Slash commands |
| `/slack/interactions` | POST | Approval button clicks |

---

## Request Routing

Every incoming request goes through `RequestRouter.route()`:

1. **Slash command prefix match** — `/agent plan` → grace, `/agent ticket` → backlogger, etc.
2. **Keyword table** (confidence 0.9):

| Keyword | Agent |
|---|---|
| plan, feature, build, grace | grace |
| ticket, backlog, story, triage, thread | backlogger |
| code, review, pr, implement, cursor | cursor |
| codex | codex |
| gemini | gemini |
| claude | claude |
| release, ship, changelog, docs | releaser |
| risk, governance | governance |

3. **LLM routing** via OpenAI if `OPENAI_API_KEY` is set (optional)
4. **Heuristic fallback rules** (confidence 0.7) — same keyword sets, broader match
5. **Default** → backlogger (confidence 0.45)

---

## Agents

### Backlogger
- **Trigger:** `/agent ticket`, keyword `ticket/backlog/story/triage`
- **What it does:** Converts raw Slack text into a structured backlog card
- Creates a `WorkItemStatus.TRIAGE` record in SQLite via `LocalBacklogTool`
- Fires `NotionTool.create_backlog_card()` — creates a Notion page in `NOTION_DATABASE_ID`
- Fires `GitHubTool.create_issue()` — creates a real GitHub issue with acceptance criteria
- Returns task ID + Notion URL + GitHub issue URL to Slack

### Grace
- **Trigger:** `/agent plan`, keyword `plan/feature/build`
- **What it does:** End-to-end feature planning
- Asks clarifying questions if scope is unclear (returns `WAITING_FOR_INPUT`)
- If clear: creates `WorkItemStatus.TODO` card, Notion card, and a PR branch proposal
- Recommends Cursor as next agent

### Cursor
- **Trigger:** `/agent review`, keyword `code/review/pr`
- **What it does:** Code analysis and PR preparation
- Produces an implementation plan + proposed branch name (`agent/cursor-<task_id>`)
- Outputs a dry-run or live PR proposal depending on `GITHUB_TOKEN`

### Codex
- **Trigger:** `/agent codex`
- **What it does:** Implementation planning and PR handoff (Codex-operated path)
- Same tool calls as Cursor but framed for Codex execution
- Branch name pattern: `agent/codex-<task_id>`

### Gemini
- **Trigger:** `/agent gemini`
- **What it does:** Research, options, and tradeoff analysis
- Writes a structured analysis markdown note to `data/docs/`
- Does NOT write to Notion or GitHub — output is a local file path for downstream agents

### Claude
- **Trigger:** `/agent claude`
- **What it does:** Product specs, decisions, long-form reasoning memos
- Writes a product memo markdown note to `data/docs/`
- Recommends Backlogger as next agent if scope is unclear

### Releaser
- **Trigger:** `/agent release`, keyword `release/ship/changelog`
- **What it does:** Release notes + deployment approval gate
- Appends an entry to `data/docs/CHANGELOG.md`
- Creates a `deploy_release` approval record (`WAITING_FOR_APPROVAL`)
- Posts approval buttons to `#human-approval` channel in Slack

### Governance
- **Trigger:** `/agent risk`, keyword `risk/policy/pii/sensitive`
- **What it does:** Risk assessment
- Uses heuristic keyword scan (or LLM if enabled) to classify LOW/MEDIUM/HIGH
- HIGH risk → creates a `governance_approval` hold and posts to `#human-approval`

---

## Tools

### LocalBacklogTool
Wraps `Storage.create_work_item()`. Every agent call lands here first — it is the always-on source of truth regardless of Notion/GitHub state.

### NotionTool
```python
POST https://api.notion.com/v1/pages
Authorization: Bearer <NOTION_TOKEN>
Notion-Version: 2022-06-28
```
Creates a Notion page with:
- Title property (`Name` by default, configurable via `NOTION_TITLE_PROPERTY`)
- Status property (`Status`, configurable) mapped to Triage/Todo/Doing/Done
- Body blocks: description paragraph + acceptance criteria bullets + dependencies bullets

**Guard:** if `NOTION_TOKEN` or `NOTION_DATABASE_ID` is missing → returns a dry-run `AgentAction` (nothing written).

### GitHubTool — three modes

| Mode | When | What |
|---|---|---|
| **live** | `GITHUB_ISSUES_ENABLED=true` + `GITHUB_TOKEN` + `GITHUB_REPO` set | Real POST to `api.github.com`, returns issue URL |
| **ssh-bridge** | `GITHUB_ISSUE_BRIDGE_ENABLED=true` + SSH key present | Writes a JSON file to `.github/slack-agent-issues/`, commits + pushes via SSH; a GitHub Actions workflow creates the issue |
| **dry-run** | Neither above | Stores proposal locally only |

Issues are tagged with labels `["ai-agent", "backlog"]` and include `Slack-Agent-Task: <task_id>` in the body for later polling.

PR proposals always return a branch name `agent/<agent>-<task_id>` — they never actually create a branch.

### DocsTool
Writes markdown files to `data/docs/`:
- `write_note()` → `data/docs/<task_id>-<safe-title>.md`
- `append_changelog_entry()` → appends to `data/docs/CHANGELOG.md`

---

## Storage (SQLite)

**File:** `data/agent_team.db`

| Table | Purpose |
|---|---|
| `tasks` | One row per agent invocation. Columns: task_id, channel_id, requested_by, source_text, thread_ts, assigned_agent, status, risk_level, metadata_json, created_at, updated_at |
| `work_items` | Backlog cards. Columns: work_item_id, task_id, title, description, acceptance_json, dependencies_json, source_thread, confidence_score, provider, external_id, created_at, status |
| `approvals` | Deployment/governance holds. Columns: approval_id, task_id, requested_action, requested_by, channel_id, status, approved_by, details_json, created_at, updated_at |
| `audit_events` | Full event log. Every route decision, task completion, and approval decision is logged here with actor_type, actor_name, action, details |

**Task statuses:** `in_progress` → `completed` / `waiting_for_input` / `waiting_for_approval` / `cancelled`

**Risk levels:** `low` / `medium` / `high`

---

## Approval Flow

1. Releaser (or Governance) creates an `AgentAction` with `requires_approval=True`
2. Orchestrator calls `Storage.create_approval()` → status = `pending`
3. Orchestrator posts Slack Block Kit message to `#human-approval` with Approve / Reject buttons
4. Human clicks button → `POST /slack/interactions`
5. `Orchestrator.handle_interaction()` → updates approval to `approved`/`rejected`, updates task to `completed`/`cancelled`, logs audit event
6. Slack message is updated in-place (`replace_original: true`)

---

## PropertyPeek Control Plane Mode

When set up, the system reads live project state from:
```
C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\02 Backlog\backlog.yaml
```

**`GET /propertypeek/status`** returns:
- active milestone, M0 status, story count
- board-only story IDs (reconciliation warnings)
- selected smoke story ID
- GitHub repo + Notion database config check

**`/agent propertypeek smoke`** (or `/agent pp smoke`) runs a full 6-agent handoff:
```
Human → Backlogger → Gemini → Claude → Grace → Codex → Releaser → Human Approver
```
Each step posts to Slack in real time. The full transcript is saved to `data/docs/propertypeek-transcript-<run_id>.md`.

**Notion sync scripts (PowerShell):**
```powershell
# Mirror active backlog to Notion
.\scripts\sync-propertypeek-backlog.ps1

# Mirror entire Agile folder to Notion
.\scripts\sync-propertypeek-agile-folder-to-notion.ps1

# Bidirectional sync (dry-run default)
.\scripts\sync-propertypeek-agile-bidirectional.ps1
.\scripts\sync-propertypeek-agile-bidirectional.ps1 -Apply
```

---

## Live Credentials (configured in `.env`)

| Service | Status |
|---|---|
| Slack | Bot token + signing secret — **READY** |
| Notion | Token + database ID `4922dd58963345a99f7ab14de200c472` — **READY** |
| GitHub | Token + repo `Jimmycarroll2021/propertypeek2.0` — **READY** |
| Slack default channel | `#ai-command-centre` |
| Slack approval channel | `#human-approval` |
| Public URL | `https://desktop.aidesktop.online` |

---

## Running the Server

```powershell
# First time
.\scripts\bootstrap.ps1

# Dev server
.\scripts\start-dev.ps1
# http://127.0.0.1:8088/

# Docker (production)
docker compose up --build
# Joins kg-guacnet network; Caddy routes /slack/* to this container
```

**Tests:**
```powershell
python -m unittest discover -s tests -v
.\scripts\run-mock-project.ps1      # mock end-to-end (no real Slack needed)
.\scripts\run-propertypeek-smoke.ps1  # PropertyPeek specific smoke
```

---

## Known Issue: Work Items Stuck as `provider=local`

All 26 existing work items in `agent_team.db` have `provider=local` meaning the Notion mirror never fired during the smoke runs. The credentials are present and correctly wired. The likely cause is that the smoke runs pre-dated when `NOTION_TOKEN` was added to `.env`, or the runs used a separate test database (`smoke-agent-team.db`). New runs with the current `.env` should write to Notion correctly.
