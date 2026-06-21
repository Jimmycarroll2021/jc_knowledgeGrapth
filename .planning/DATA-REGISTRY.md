# Data Registry

**Project:** KnowledgeGraph
**Purpose:** Classify important data stores and artifacts.

Canonical catalog: see .planning/DATA-CATALOG.md

## Data Classes

| Class | Meaning | Default Policy |
|-------|---------|----------------|
| Source | Raw or original input material | Preserve and track provenance |
| Compiled | Human/agent-processed knowledge derived from sources | Update through documented workflows |
| Runtime | App databases, state files, transcripts, queues | Back up before migration or cleanup |
| Generated | Derived output that can be recreated | Mark source and generation method |
| Config | Settings and environment files | Document keys, not secrets |
| Temp | Installer extracts, scratch files, ephemeral output | Classify before deletion |
| External | Data that lives outside KnowledgeGraph | Store path and contract only |

## Known Data Stores

| Path | Class | Purpose | Notes |
|------|-------|---------|-------|
| `raw` | Source | Intake material, web captures, assets | Do not overwrite during compilation |
| `papers` | Source/reference | Paper files or references | Link to `paper-notes` where possible |
| `paper-notes` | Compiled | Notes derived from paper sources | Keep provenance links |
| `concepts` | Compiled | Concept wiki layer | Canonical knowledge output |
| `algorithms` | Compiled | Algorithm notes | Canonical knowledge output |
| `books` | Source/reference | Book notes or source material | Needs source policy |
| `people` | Compiled | Entity/person notes | Link to concepts and papers |
| `manifests/sources.csv` | Provenance/control | Source registry | Treat as canonical tracking data |
| `logs/ingest-log.md` | Operational history | Ingest/process log | Append-only by default |
| `tools/slack-agent-team/data/agent_team.db` | Runtime | Agent-team SQLite state | Back up before schema/data changes |
| `tools/slack-agent-team/data/docs` | Generated/runtime | Agent outputs and transcripts | Keep linked to originating task |
| `tools/slack-agent-team/data/propertypeek-agile-notion-manifest.json` | Runtime/sync state | Notion sync manifest | Do not hand-edit without plan |
| `tools/slack-agent-team/data/propertypeek-agile-bidirectional-report.json` | Generated/report | Bidirectional sync report | Generated evidence |
| `tools/slack-agent-team/.env` | Config/secrets | Slack, Notion, GitHub, OpenAI config | Reference keys only |
| `.planning` | Control plane | GSD planning artifacts | Canonical project state |
| `.codex` | Runtime/config | Local GSD/Codex install | Regeneratable by installer |

## External Data References

| Path | Class | Purpose |
|------|-------|---------|
| `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\02 Backlog\backlog.yaml` | External source | PropertyPeek backlog source |
| `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\03 Board\Board.md` | External source | PropertyPeek board source |
| `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\AGENT-ROSTER.md` | External source | PropertyPeek agent roster |

## Backup Policy Draft

- Back up runtime databases before schema changes, cleanup, or sync experiments.
- Treat external writeback from Notion as high risk until conflict rules are formalized.
- Keep generated reports, but do not treat them as source of truth.
- Classify temp folders before deleting or moving them.

---
*Created during KnowledgeGraph GSD kickoff.*
