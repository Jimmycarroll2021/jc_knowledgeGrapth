# Tool Index

**Project:** KnowledgeGraph
**Purpose:** Inventory active tools hosted inside the workspace.

## Active Tools

### `tools/slack-agent-team`

| Field | Value |
|-------|-------|
| Status | Active MVP |
| Purpose | Slack-operated AI agent control plane for turning messy Slack requests into tracked delivery artifacts, with optional Notion and GitHub mirroring |
| Path | `C:\Users\j_car\KnowledgeGraph\tools\slack-agent-team` |
| Entrypoint | `.\scripts\start-dev.ps1` |
| Config | `tools/slack-agent-team/.env` |
| Data | `tools/slack-agent-team/data` |
| Main database | `tools/slack-agent-team/data/agent_team.db` |
| Logs/Outputs | `tools/slack-agent-team/data/docs` |
| Secret Policy | Document env var names only. Never copy values |
| Health Check | dashboard/server health endpoint or local app status page, exact command to be finalized |
| Known Risks | Notion schema contract, PropertyPeek writeback safety, router/profile drift, external write idempotency |
| Detailed project card | `.planning/AGENT-TEAM-CONTEXT.md` |

**Runtime:** Python app, local server on port `8088`

**Known limitation:** exact health-check command still needs finalization.

**Known commands:**

```powershell
.\scripts\bootstrap.ps1
.\scripts\start-dev.ps1
```

**Known Slack command surface:**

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

**Agent roles exposed by tool:**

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

## Candidate/Unclassified Tools

| Tool/Area | Status | Path | Entrypoint | Config | Data | Logs/Outputs | Secret Policy | Health Check | Known Risks | Needed Action |
|-----------|--------|------|------------|--------|------|--------------|---------------|--------------|-------------|---------------|
| `knowledgeforge` | Unclassified | `knowledgeforge` | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | Could be tool, research module, or archived project | Determine whether this is a tool, research module, or archived project |
| `scripts` | Active automation | `scripts` | Script-specific | Script-specific | Script-specific | Script-specific | Do not print secrets from scripts | Command inventory needed | Unknown side effects until inventoried | Create command inventory and safety labels |
| TightVNC/remote desktop temp assets | Unclassified operational residue | `tmp-*` and related folders/files | Unknown | Unknown | Unknown | Unknown | Treat as sensitive until classified | Unknown | May include installer residue or operational access assets | Classify before cleanup or promotion |

## Tool Promotion Checklist

A folder becomes an indexed tool when it has:

- Purpose.
- Owner or responsible role.
- Entrypoint command.
- Config path.
- Data path.
- Logs or output path.
- Secret policy.
- Health or smoke check.
- Known limitations.

---
*Updated during Phase 2 execution.*
