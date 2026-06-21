# External References

**Project:** KnowledgeGraph
**Purpose:** Canonical map of linked systems and external source-of-truth boundaries.

## PropertyPeek

PropertyPeek Agile files live outside KnowledgeGraph and are external source references unless a later plan explicitly scopes edits to them.

| Artifact | Path | Role |
|----------|------|------|
| Backlog | `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\02 Backlog\backlog.yaml` | Backlog source |
| Board | `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\03 Board\Board.md` | Board source |
| Agent roster | `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\AGENT-ROSTER.md` | Agent roster source |

## Slack

Slack integration is owned through `tools/slack-agent-team`.

Config key names:

- `SLACK_SIGNING_SECRET`
- `SLACK_BOT_TOKEN`
- `SLACK_DEFAULT_CHANNEL`
- `SLACK_APPROVAL_CHANNEL`

Do not include token values.

## Notion

Notion integration is owned through `tools/slack-agent-team`.

Config key names:

- `NOTION_TOKEN`
- `NOTION_DATABASE_ID`
- `NOTION_TITLE_PROPERTY`
- `NOTION_STATUS_PROPERTY`
- `NOTION_STATUS_PROPERTY_TYPE`
- `NOTION_STATUS_TRIAGE`
- `NOTION_STATUS_TODO`
- `NOTION_STATUS_DOING`
- `NOTION_STATUS_DONE`

Do not include token values.

## GitHub

GitHub integration is owned through `tools/slack-agent-team`.

Config key names:

- `GITHUB_TOKEN`
- `GITHUB_REPO`
- `GITHUB_ISSUES_ENABLED`
- `GITHUB_ISSUE_BRIDGE_ENABLED`
- `GITHUB_SSH_REPO`
- `GITHUB_SSH_KEY_PATH`
- `GITHUB_ISSUE_BRIDGE_PATH`
- `GITHUB_DEFAULT_BASE_BRANCH`

Do not include token values.

## Claude/Codex Memory

Historical project memory may exist outside KnowledgeGraph under assistant runtime folders. Treat it as historical reference, not canonical source of truth. Durable project state should be copied into `.planning` as summaries and decisions, not kept only in chat/session memory.

## Rules for External References

- External paths are references unless a plan explicitly scopes edits to them.
- Do not include token values.
- Do not assume Notion, Slack, or GitHub is source of truth unless a contract states that explicitly.
- Prefer dry-run for external writes until live write intent is explicit.
- Record source-of-truth boundaries in `.planning/INTEGRATION-CONTRACTS.md`.

---
*Created during Phase 2 execution.*
