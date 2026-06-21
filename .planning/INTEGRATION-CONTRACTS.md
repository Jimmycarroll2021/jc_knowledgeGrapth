# Integration Contracts

**Project:** KnowledgeGraph
**Primary integration tool:** `tools/slack-agent-team`

This file documents integration behavior without exposing secrets.

## External Reference Map

Linked-system paths and source-of-truth boundaries are cataloged in `.planning/EXTERNAL-REFERENCES.md`. Use that file when deciding whether PropertyPeek, Slack, Notion, GitHub, or assistant memory is canonical, mirrored, generated, or reference-only.

## Runtime Topology

| Item | Value |
|------|-------|
| App | `tools/slack-agent-team` |
| Local port | `8088` |
| Public base URL | Defined by `PUBLIC_BASE_URL` in `.env` |
| Database path | Defined by `DATABASE_PATH`, currently intended as `./data/agent_team.db` |
| Docs output path | Defined by `DOCS_ROOT`, currently intended as `./data/docs` |
| Docker/network | Docker support exists; prior memory mentions `kg-guacnet` |

## Slack Contract

| Area | Contract |
|------|----------|
| Slash command | `/agent` |
| Events | App mentions and message events routed into local app |
| Interactivity | Approval/action endpoints handled by local app |
| Required secrets | `SLACK_SIGNING_SECRET`, `SLACK_BOT_TOKEN` |
| Channels | `SLACK_DEFAULT_CHANNEL`, `SLACK_APPROVAL_CHANNEL` |
| Safety | Signing verification required unless explicitly local/insecure mode |
| Local exception | `ALLOW_INSECURE_LOCAL` may be acceptable only for controlled local testing |

## Agent Routing Contract

| Agent | Expected Use |
|-------|--------------|
| `backlogger` | Convert requests to backlog cards |
| `grace` | Plan and implement delivery work |
| `cursor` | Code analysis and PR metadata |
| `codex` | Implementation plans and handoffs |
| `gemini` | Research and tradeoff analysis |
| `claude` | Specs, decisions, long-form reasoning |
| `releaser` | Release notes and deployment readiness |
| `governance` | Risk, policy, approval holds |

**Refinement needed:** Ensure dashboard profiles, router prompts, heuristic routing, and docs list the same agent set.

## Notion Contract

| Area | Contract |
|------|----------|
| Required secrets | `NOTION_TOKEN`, `NOTION_DATABASE_ID` |
| Title property | `NOTION_TITLE_PROPERTY` |
| Status property | `NOTION_STATUS_PROPERTY` |
| Status type | `NOTION_STATUS_PROPERTY_TYPE` |
| Status mappings | `NOTION_STATUS_TRIAGE`, `NOTION_STATUS_TODO`, `NOTION_STATUS_DOING`, `NOTION_STATUS_DONE` |
| Agile sync properties | `Task ID`, `Source Thread`, `Agent` should be treated as required for richer sync |
| Page title convention | PropertyPeek pages should include stable markers such as `[PP <story-id>]` |
| Source of truth | Local Agile files are canonical unless a controlled bidirectional writeback is approved |

Required schema fields:

- `Title`
- `Status`
- `Task ID`
- `Source Thread`
- `Agent`

Exact property names must be confirmed against the Notion database before live writes are expanded.

Notion is a mirror/snapshot unless writeback is explicitly approved. Bidirectional writeback defaults to dry-run until conflict rules are formalized.

**Open policy:** Define which Notion fields can be edited and written back, who approves writeback, and how conflicts are resolved.

## GitHub Contract

| Area | Contract |
|------|----------|
| Required token mode keys | `GITHUB_TOKEN`, `GITHUB_REPO`, `GITHUB_ISSUES_ENABLED` |
| SSH bridge keys | `GITHUB_ISSUE_BRIDGE_ENABLED`, `GITHUB_SSH_REPO`, `GITHUB_SSH_KEY_PATH`, `GITHUB_ISSUE_BRIDGE_PATH` |
| Default branch | `GITHUB_DEFAULT_BASE_BRANCH` |
| Issue idempotency | Use stable title/body markers, especially for PropertyPeek story IDs |
| PR handoff | Proposal branches and PR metadata should be generated, not silently pushed |

**Open policy:** Standardize external IDs so repeated Slack runs do not duplicate issues.

## PropertyPeek Source Contract

| Item | Path/Rule |
|------|-----------|
| Project root | `PP_PROJECT_ROOT` |
| Backlog path | `PP_BACKLOG_PATH` |
| Board path | `PP_BOARD_PATH` |
| Agent roster path | `PP_AGENT_ROSTER_PATH` |
| Canonical source | Local PropertyPeek Agile files |
| Notion role | Mirror/snapshot unless writeback is explicitly approved |
| Smoke flow | Backlogger -> Gemini -> Claude -> Grace -> Codex -> Releaser -> Human approval |

## Persistence and Audit Contract

| Store | Purpose |
|-------|---------|
| `tasks` | Agent task records |
| `work_items` | Backlog/work item records |
| `approvals` | Approval requests and decisions |
| `audit_events` | Event history and operational audit |

## Safety Policy

- Local state is authoritative if external writes fail.
- Dry-run should be default for bidirectional sync and high-risk writeback.
- Human approval is required for release/governance actions.
- Production-impacting actions should be proposal-only unless explicitly approved.
- External write reports should include provider, mode, external ID or URL, error class, retryability, and whether local state remains authoritative.
- PII-bearing requests must route to Governance, be redacted before persistence where possible, and must not be mirrored to Notion or GitHub without explicit approval.

## Dry-Run and Live-Write Matrix

| Integration | Default Mode | Live-Write Precondition | Idempotency Key | Failure Handling |
|-------------|--------------|-------------------------|-----------------|------------------|
| Slack messages | Live for configured local app commands | Valid signing secret and explicit operator command | Slack event/request ID | Local audit event remains authoritative |
| Notion backlog mirror | Dry-run until schema confirmed | Confirmed database schema, explicit live sync intent, and no raw PII | Stable page title marker such as `[PP <story-id>]` | Keep local state authoritative; record provider error |
| Notion bidirectional writeback | Dry-run | Conflict rules are approved and writeback scope is explicit | Local file path plus Notion page ID | Block writeback and record conflict |
| GitHub issues | Dry-run unless issues enabled | `GITHUB_ISSUES_ENABLED=true`, stable title/body markers, and no raw PII | Story ID or stable body metadata marker | Keep local backlog authoritative; retry only if idempotent |
| PropertyPeek local Agile files | Dry-run | Explicit writeback approval and backup path | File path plus story/task ID | Do not overwrite; report conflict and stop |

Notion bidirectional writeback and PropertyPeek local file writes default to dry-run until conflict rules are approved.

## Verification/UAT Contract

Before making the agent team part of daily operations, define or confirm:

- Slack smoke command and expected messages.
- Local database records expected after a request.
- Notion card/page expectations.
- GitHub issue expectations.
- Failure-mode checks for missing tokens, invalid schema, duplicate external IDs, and Notion writeback conflicts.

---
*Created during KnowledgeGraph GSD kickoff.*
