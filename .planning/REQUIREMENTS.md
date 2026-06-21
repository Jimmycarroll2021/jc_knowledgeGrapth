# Requirements: KnowledgeGraph

**Defined:** 2026-04-30
**Core Value:** Make local project knowledge easy to find, trust, update, and turn into executable work.

## v1 Requirements

### Planning Foundation

- [x] **PLAN-01**: Workspace has a `.planning/PROJECT.md` that describes what KnowledgeGraph is and how it should be used.
- [x] **PLAN-02**: Workspace has a `.planning/config.json` that captures GSD workflow preferences for Codex.
- [x] **PLAN-03**: Workspace has a `.planning/STATE.md` that records current focus and next actions.
- [x] **PLAN-04**: Workspace has a `.planning/ROADMAP.md` that breaks organization work into phases.

## Phase 1 Evidence

The Phase 1 planning foundation is represented by:

- `.planning/PROJECT.md`
- `.planning/config.json`
- `.planning/STATE.md`
- `.planning/ROADMAP.md`
- `.planning/REQUIREMENTS.md`
- `.planning/KICKOFF.md`
- `.planning/AGENT-OPERATING-MODEL.md`
- `.planning/QUALITY-GATES.md`
- `.planning/SCALE-REFINEMENT-BACKLOG.md`

### Workspace Map

- [ ] **MAP-01**: Top-level KnowledgeGraph directories are documented with purpose and ownership.
- [ ] **MAP-02**: Tool projects under `tools/` are indexed with entrypoints, config, and data locations.
- [ ] **MAP-03**: Runtime data stores are identified without exposing secrets.
- [ ] **MAP-04**: External project links, including PropertyPeek control-plane paths, are documented.

### Slack/Notion Agent Team Context

- [ ] **AGNT-01**: `tools/slack-agent-team` is documented as a first-class KnowledgeGraph tool project.
- [ ] **AGNT-02**: Agent-team runtime data locations are recorded.
- [ ] **AGNT-03**: Agent-team configuration locations are recorded without secret values.
- [ ] **AGNT-04**: Known Notion sync artifacts are recorded and separated from auth secrets.

### Operating Workflow

- [x] **OPS-01**: There is a repeatable process for adding new notes, tools, and project data to KnowledgeGraph.
- [x] **OPS-02**: There is a convention for where generated outputs, logs, and manifests should live.
- [x] **OPS-03**: There is a convention for when to update `.planning/PROJECT.md`, `.planning/STATE.md`, and `.planning/ROADMAP.md`.
- [x] **OPS-04**: Follow-up work can be planned through GSD phase commands after a fresh Codex session loads the local skills.

### Workspace Intelligence

- [ ] **KG-201**: Generate a durable index of notes, papers, manifests, scripts, and tools.
- [ ] **KG-202**: Add freshness metadata for important indexes.
- [ ] **KG-203**: Identify stale, duplicate, or orphaned generated artifacts.
- [ ] **KG-204**: Define naming conventions for new project areas.
- [ ] **KG-205**: Define where agent transcripts and task outputs should live.

## v2 Requirements

### Automation

- **AUTO-01**: Automatically generate a full codebase/workspace map.
- **AUTO-02**: Add scripts to refresh indexes and detect stale paths.
- **AUTO-03**: Add health checks for tool projects such as `slack-agent-team`.

### Integrations

- **INT-01**: Mirror selected KnowledgeGraph planning outputs into Notion.
- **INT-02**: Connect Slack commands to KnowledgeGraph planning/state queries.
- **INT-03**: Link GitHub Issues or PRs back to relevant KnowledgeGraph context.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Secret extraction | Auth values should not be copied into planning docs |
| Data migration | Initialization should not move existing files |
| Full code audit | Requires explicit follow-up and likely testing/validation |
| Global GSD install | Local install is sufficient for this workspace |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| PLAN-01 | Phase 1 | Complete |
| PLAN-02 | Phase 1 | Complete |
| PLAN-03 | Phase 1 | Complete |
| PLAN-04 | Phase 1 | Complete |
| MAP-01 | Phase 2 | Pending |
| MAP-02 | Phase 2 | Pending |
| MAP-03 | Phase 2 | Pending |
| MAP-04 | Phase 2 | Pending |
| AGNT-01 | Phase 3 | Pending |
| AGNT-02 | Phase 3 | Pending |
| AGNT-03 | Phase 3 | Pending |
| AGNT-04 | Phase 3 | Pending |
| OPS-01 | Phase 4 | Complete |
| OPS-02 | Phase 4 | Complete |
| OPS-03 | Phase 4 | Complete |
| OPS-04 | Phase 4 | Complete |

| KG-201 | Phase 5 | Pending |
| KG-202 | Phase 5 | Pending |
| KG-203 | Phase 5 | Pending |
| KG-204 | Phase 5 | Pending |
| KG-205 | Phase 5 | Pending |

**Coverage:**
- v1 requirements: 16 total
- Phase 5 requirements: 5 total
- Mapped to phases: 21
- Unmapped: 0

---
*Requirements defined: 2026-04-30*
*Last updated: 2026-04-30 after executing Phase 1 planning-foundation hardening*
