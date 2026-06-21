# Data Catalog

**Project:** KnowledgeGraph
**Purpose:** Canonical catalog for source, compiled, runtime, generated, config, manifest, external, temp, and unclassified data.

## Canonical Sources

| Path | Purpose | Policy |
|------|---------|--------|
| `raw` | Inbox, web captures, assets, source material | Preserve and derive into compiled notes |
| `papers` | Paper files or source references | Preserve provenance |
| `books` | Book notes or source/reference material | Preserve provenance |
| `manifests/sources.csv` | Source registry | Treat as canonical tracking data |

## Compiled Knowledge

| Path | Purpose | Policy |
|------|---------|--------|
| `concepts` | Concept wiki layer | Update through compilation workflow |
| `paper-notes` | Notes derived from papers | Link back to source papers |
| `algorithms` | Algorithm notes | Keep source references where possible |
| `people` | Entity/person notes | Link to papers, concepts, and projects |

## Runtime State

| Path | Purpose | Policy |
|------|---------|--------|
| `tools/slack-agent-team/data/agent_team.db` | SQLite runtime state for agent team | Back up before migration or cleanup |
| `tools/slack-agent-team/data/propertypeek-agile-notion-manifest.json` | Notion sync state | Do not hand-edit without a plan |
| `logs/ingest-log.md` | Operational ingest history | Append-only by default |

## Generated Outputs

| Path | Purpose | Policy |
|------|---------|--------|
| `tools/slack-agent-team/data/docs` | Agent outputs, task docs, transcripts | Keep linked to originating task |
| `tools/slack-agent-team/data/propertypeek-agile-bidirectional-report.json` | Bidirectional sync report | Treat as generated evidence |

Notion sync handling:

- `tools/slack-agent-team/data/propertypeek-agile-notion-manifest.json` is runtime sync state.
- `tools/slack-agent-team/data/propertypeek-agile-bidirectional-report.json` is generated sync report/evidence.
- Notion is a mirror/snapshot unless writeback is explicitly approved.
- Bidirectional writeback defaults to dry-run until conflict rules are formalized.

## Config and Secrets

| Path | Purpose | Policy |
|------|---------|--------|
| `tools/slack-agent-team/.env` | Slack, Notion, GitHub, OpenAI, PropertyPeek settings | Document key names only, never values |
| `.obsidian` | Obsidian app config | Let Obsidian own routine changes |
| `.codex` | Local Codex/GSD runtime | Regeneratable by installer |

## PII-Bearing Inputs

| Path/Surface | Purpose | Policy |
|--------------|---------|--------|
| Slack `/agent` requests | User-submitted operational requests | Detect and redact obvious PII before persistence; route to Governance |
| `tasks.source_text` in `tools/slack-agent-team/data/agent_team.db` | Persisted task request text | Store redacted text when PII is detected |
| Generated docs/transcripts | Agent output and audit evidence | Do not include raw PII unless explicitly approved |
| Notion/GitHub mirrors | External backlog/work tracking | Do not mirror raw PII by default |

## Manifests and Logs

| Path | Purpose | Policy |
|------|---------|--------|
| `manifests` | Source and provenance manifests | Update when sources change |
| `logs` | Operational logs | Append-only unless a cleanup plan is approved |

## External References

| Path | Purpose | Policy |
|------|---------|--------|
| `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\02 Backlog\backlog.yaml` | PropertyPeek backlog source | External source reference |
| `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\03 Board\Board.md` | PropertyPeek board source | External source reference |
| `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\AGENT-ROSTER.md` | PropertyPeek roster source | External source reference |

## Temp and Unclassified

| Path | Purpose | Policy |
|------|---------|--------|
| `tmp-*` | Temporary or operational residue | Requires explicit approval before cleanup |
| VNC/remote-access artifacts | Remote access setup or installer residue | Requires explicit approval before cleanup |
| `knowledgeforge` | Unclassified tool/research area | Index before editing |

---
*Created during Phase 2 execution.*
