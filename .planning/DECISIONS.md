# Decisions

**Project:** KnowledgeGraph

## Decision Log

| ID | Date | Decision | Rationale | Status |
|----|------|----------|-----------|--------|
| D-001 | 2026-04-30 | Treat KnowledgeGraph as both knowledge vault and project control plane | The workspace contains compiled knowledge, source material, operations docs, scripts, and active tools | Active |
| D-002 | 2026-04-30 | Install GSD locally under `.codex` | Keeps GSD scoped to KnowledgeGraph rather than changing global runtime behavior | Active |
| D-003 | 2026-04-30 | Use `.planning` as the canonical project control layer | Provides durable state, roadmap, requirements, contracts, and indexes for agents | Active |
| D-004 | 2026-04-30 | Keep secrets out of planning docs | Slack, Notion, GitHub, and OpenAI credentials exist in config and must not leak | Active |
| D-005 | 2026-04-30 | Treat local PropertyPeek Agile files as canonical over Notion mirrors | Current sync behavior appears to mirror local state outward, with bidirectional writeback requiring stricter controls | Proposed |
| D-006 | 2026-04-30 | Prioritize indexes and contracts before deeper automation | Agents scale better when they can read maps and contracts instead of rediscovering filesystem state | Active |
| D-007 | 2026-04-30 | Require explicit approval before moving or deleting existing data | KnowledgeGraph contains source, compiled, runtime, generated, config, temp, and external references that must not be conflated | Active |
| D-008 | 2026-04-30 | Keep root git/versioning as an open decision | Versioning affects backup, privacy, generated artifacts, and collaboration strategy | Open |
| D-009 | 2026-04-30 | Notion remains a mirror/snapshot until writeback conflict rules are approved | Prevents external edits from becoming accidental source of truth | Active |
| D-010 | 2026-04-30 | Stable external IDs are required before expanding Notion/GitHub mirroring | Prevents duplicate cards/issues and makes retries safe | Active |
| D-011 | 2026-04-30 | Slack may be an operational command surface, but it is not the only source of truth | Durable project state remains in `.planning` and local canonical files | Active |
| D-012 | 2026-04-30 | PII-bearing Slack requests route to Governance and are redacted before persistence | Prevents accidental backlog, Notion, GitHub, or LLM propagation of personal data | Active |

## Open Decisions

| ID | Question | Impact |
|----|----------|--------|
| OD-001 | Should KnowledgeGraph root be version-controlled? | Affects history, rollback, backup, and collaboration |
| OD-002 | Should Slack become the primary command surface for KnowledgeGraph operations? | Affects agent-team roadmap and integration priority |
| OD-003 | Which Notion fields are allowed to write back into local files? | Affects sync safety and conflict handling |
| OD-004 | Which temp/remote-access artifacts should be retained? | Affects workspace hygiene and operational recovery |
| OD-005 | What is the canonical backup strategy for runtime databases and manifests? | Affects data safety |
| OD-006 | Should moving or deleting existing data require a written phase plan? | Affects cleanup speed and safety |

---
*Created during KnowledgeGraph GSD kickoff.*
