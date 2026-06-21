# Scale and Refinement Backlog

**Project:** KnowledgeGraph
**Purpose:** Move the workspace from useful to best-in-class.

## P0: Foundation

These are P0 follow-up items owned by Phase 2 and Phase 3 after Phase 1 planning foundation closes.

- [x] **KG-001:** Create `.planning/WORKSPACE-MAP.md` with top-level directories, purpose, and canonical status.
- [x] **KG-002:** Create `.planning/TOOL-INDEX.md` covering `tools/slack-agent-team` and any other active tools.
- [x] **KG-003:** Create `.planning/DATA-CATALOG.md` separating canonical data, runtime data, generated artifacts, logs, and temp files.
- [x] **KG-004:** Create `.planning/DECISIONS.md` for architectural and operating decisions.
- [x] **KG-005:** Create `.planning/INTEGRATION-CONTRACTS.md` for Slack, Notion, GitHub, and PropertyPeek.

`KG-004` and `KG-005` continue into Phase 3 refinement because integration decisions and contracts need deeper Slack/Notion agent-team work.

## P1: Slack/Notion Agent Team

- [ ] **KG-101:** Document `tools/slack-agent-team` entrypoints, scripts, config keys, and data stores.
- [ ] **KG-102:** Document Notion sync artifacts and clarify source of truth for mirrored backlog cards.
- [ ] **KG-103:** Define a safe smoke-test path that does not expose secrets or write unexpected external state.
- [ ] **KG-104:** Add operational notes for local dev, Docker, Caddy route, and port `8088`.
- [ ] **KG-105:** Decide whether Slack becomes the primary command surface for KnowledgeGraph.

## P2: Workspace Intelligence

- [ ] **KG-201:** Generate a durable index of notes, papers, manifests, scripts, and tools.
- [ ] **KG-202:** Add freshness metadata for important indexes.
- [ ] **KG-203:** Identify stale, duplicate, or orphaned generated artifacts.
- [ ] **KG-204:** Define naming conventions for new project areas.
- [ ] **KG-205:** Define where agent transcripts and task outputs should live.

## P3: Automation

- [ ] **KG-301:** Add a workspace health-check script for missing indexes and stale paths.
- [ ] **KG-302:** Add a secret-safe config inventory script that lists env var names only.
- [ ] **KG-303:** Add a data-catalog refresh script.
- [ ] **KG-304:** Add integration contract checks for Slack/Notion/GitHub config completeness.
- [ ] **KG-305:** Add a dry-run first workflow for external writes.

## P4: Best-in-Class Operations

- [ ] **KG-401:** Add a weekly stewardship loop for state, roadmap, and data catalog freshness.
- [ ] **KG-402:** Add a project scorecard based on discoverability, safety, traceability, and operability.
- [ ] **KG-403:** Add a "new tool intake" checklist.
- [ ] **KG-404:** Add a "new data source intake" checklist.
- [ ] **KG-405:** Add a recovery guide for broken local integrations.

## Current Recommendation

Start with `KG-001` through `KG-005`. They create the indexes and contracts that make every later agent action cheaper and safer.

---
*Initialized during GSD kickoff for KnowledgeGraph.*
