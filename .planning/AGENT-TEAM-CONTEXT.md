# Agent Team Context

**Project:** KnowledgeGraph
**Tool:** `tools/slack-agent-team`

## Purpose

`tools/slack-agent-team` is the active Slack-operated AI agent control plane. It receives Slack `/agent` commands, routes work to specialist agents, persists local state, and optionally mirrors backlog/work artifacts to Notion and GitHub.

## Local Path

`C:\Users\j_car\KnowledgeGraph\tools\slack-agent-team`

## Runtime Topology

| Item | Value |
|------|-------|
| App port | `8088` |
| Entrypoint | `.\scripts\start-dev.ps1` |
| Runtime DB | `tools/slack-agent-team/data/agent_team.db` |
| Generated docs/transcripts | `tools/slack-agent-team/data/docs` |
| Config path | `tools/slack-agent-team/.env` |

## Slack Command Surface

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
/agent propertypeek smoke
```

## Agent Roster

| Agent | Role |
|-------|------|
| `backlogger` | Converts messy Slack requests into clean backlog cards |
| `grace` | Plans and implements delivery work |
| `cursor` | Analyzes code and prepares PR metadata |
| `codex` | Produces implementation plans and PR handoffs |
| `gemini` | Research, options, tradeoffs |
| `claude` | Product specs, decisions, long-form reasoning |
| `releaser` | Release notes and deployment readiness |
| `governance` | Policy, risk, approval checks |

## Persistence

Local SQLite persistence is the first durable write before optional Notion or GitHub writes.

Known tables from prior project memory:

- `tasks`
- `work_items`
- `approvals`
- `audit_events`

## Generated Outputs

Agent outputs, task docs, transcripts, and run reports live under:

`tools/slack-agent-team/data/docs`

## PropertyPeek Mode

PropertyPeek mode reads external Agile files from:

- `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\02 Backlog\backlog.yaml`
- `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\03 Board\Board.md`
- `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\AGENT-ROSTER.md`

## Known Gaps

- Exact health-check command still needs finalization.
- Notion schema contract needs confirmation against the live database before expanding writes.
- Stable external IDs are required before scaling Notion/GitHub mirroring.
- Router, dashboard agent list, and documented agent roster should be reconciled before daily operations.

## Safe Operating Rules

- Do not include secret values.
- Do not modify `tools/slack-agent-team/data/agent_team.db` during planning work.
- Treat Notion as a mirror/snapshot until writeback conflict rules are approved.
- Default external writes to dry-run unless live intent is explicit.

---
*Created during Phase 3 execution.*
