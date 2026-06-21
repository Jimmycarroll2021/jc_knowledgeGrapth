---
phase: 5
name: Workspace Intelligence
date: 2026-04-30
status: context-captured
---

# Phase 5: Workspace Intelligence — Context

## Domain

Generate a durable, agent-readable index of KnowledgeGraph content (notes, papers, manifests, scripts, tools) so future agents can locate knowledge without broad filesystem searching. Directly serves the core value: make local project knowledge easy to find, trust, update, and turn into executable work.

## Decisions

### Scope

Phase 5 covers P2 Workspace Intelligence items (KG-201 to KG-205) from the Scale-Refinement Backlog. P1 Slack/Notion deepening and P3 Automation scripts are deferred — automation depends on indexes existing, and Slack/Notion operational work can run in parallel later.

**In scope:**
- Content index of notes, papers, manifests, scripts, and tools
- Freshness metadata on important indexes
- Stale/duplicate/orphaned artifact identification
- Naming conventions for new project areas (document existing pattern)
- Definition of where agent transcripts and task outputs should live

**Out of scope:**
- Health-check scripts (P3 — depends on index being stable)
- Notion/Slack mirroring of index content (P3/P4)
- Moving or deleting existing content
- Secret exposure

### Index Mechanism

**Decision: Static markdown with freshness timestamps.**

Rationale: Matches existing `.planning/*.md` pattern. No runtime dependencies. Consumable by any future agent or Codex session without tooling setup. MemPalace integration is a P4/v2 concern.

Output: `.planning/CONTENT-INDEX.md` — top-level index by category, each entry with path, description, and last-updated date.

### Naming Conventions

**Decision: Preserve and document the existing top-level category directory convention.**

Existing categories: `.codex`, `.obsidian`, `algorithms`, `books`, `concepts`, `knowledgeforge`, `logs`, `manifests`, `paper-notes`, `papers`, `people`, `raw`, `scripts`, `system`, `tools`.

New project areas belong under the most semantically appropriate existing category. If no fit exists, a new top-level directory may be created with a matching entry in `WORKSPACE-MAP.md` and `CONTENT-INDEX.md`. Do not create nested subdirectories more than 2 levels deep without explicit justification.

### Agent Transcript & Task Output Placement

**Decision: Two-tier placement.**

- **Workspace-level agent outputs:** `logs/` at KG root — for GSD execution logs, Codex session outputs, and cross-tool task results.
- **Tool-local outputs:** `tools/<tool-name>/logs/` — for outputs scoped to a specific tool project (e.g., `tools/slack-agent-team/logs/`).

Document this in `.planning/WORKFLOW-CONVENTIONS.md` as the canonical rule.

### Git Strategy for `.planning`

**Decision: Opt-in git at KG root, tracking `.planning/**` only.**

Initialize a git repo at `C:\Users\j_car\KnowledgeGraph` if not already present. Track:
- `.planning/**`
- `tools/slack-agent-team/` source files (not `data/`, not `.env`)
- Top-level manifests and scripts

Exclude via `.gitignore`:
- `tools/*/data/` (runtime state)
- `tools/*/.env` (secrets)
- `logs/` (ephemeral outputs)
- `.codex/` (GSD local runtime)
- `*.db`, `*.sqlite`

This gives durable history for planning docs without secret exposure. Aligns with GSD Handoff open item "decide root git/versioning strategy."

**This is Phase 5 Plan Wave 1 input, not Phase 5 execution scope.** Git initialization belongs in a dedicated plan step so it can be reviewed before running.

## Deferred Ideas

- MemPalace integration for semantic search over CONTENT-INDEX (P4)
- Notion mirror of CONTENT-INDEX for external visibility (P3/INT-01)
- Automated freshness refresh script on a cron schedule (P3/KG-303)
- Slack query interface for KG content (P3/INT-02)

## Canonical Refs

- `.planning/SCALE-REFINEMENT-BACKLOG.md` — P2 items KG-201 to KG-205 define the deliverable list
- `.planning/WORKSPACE-MAP.md` — existing directory classification to extend, not replace
- `.planning/WORKFLOW-CONVENTIONS.md` — update with transcript placement rule
- `.planning/GSD-HANDOFF.md` — open items that Phase 5 resolves (versioning, stale indexes)
- `.planning/REQUIREMENTS.md` — v2 AUTO-01/AUTO-02 requirements that Phase 5 moves toward

## Claude Discretion Items

- Phase number 5 was inferred — no explicit phase arg was provided. Chose 5 as the next sequential phase after the completed 1–4 roadmap.
- Scope was selected autonomously (P2 over P1/P3) based on dependency ordering and core-value alignment.
- Git strategy decision was captured here but flagged as a plan-step input, not something to execute without review.

---
*Context captured: 2026-04-30 (headless discuss mode — all decisions made autonomously)*
