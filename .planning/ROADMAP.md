# Roadmap: KnowledgeGraph

**Created:** 2026-04-30
**Mode:** Brownfield workspace initialization
**Core Value:** Make local project knowledge easy to find, trust, update, and turn into executable work.

## Phase 1: GSD Planning Foundation

**Status:** Complete

**Goal:** Establish the minimum durable GSD planning structure for KnowledgeGraph.

**Requirements:** PLAN-01, PLAN-02, PLAN-03, PLAN-04

**Deliverables:**
- `.planning/PROJECT.md`
- `.planning/config.json`
- `.planning/REQUIREMENTS.md`
- `.planning/ROADMAP.md`
- `.planning/STATE.md`

### Plans

| Wave | Plan | Purpose |
|------|------|---------|
| Wave 1 | `01-foundation-consistency` | Harden consistency across project context, requirements, state, decisions, and quality gates |
| Wave 2 | `02-execution-readiness` | Close Phase 1 planning with roadmap annotation, runbook readiness, backlog readiness, and state handoff |

**Exit Criteria:**
- Planning docs exist and describe KnowledgeGraph as a brownfield workspace.
- Scope boundaries and secret-handling rules are explicit.

## Phase 2: Workspace Map

**Status:** Complete

**Goal:** Document the current KnowledgeGraph structure and data locations.

**Requirements:** MAP-01, MAP-02, MAP-03, MAP-04

**Deliverables:**
- Top-level directory map.
- Tool/project index.
- Data and manifest location index.
- External path references for linked projects.

### Plans

| Wave | Plan | Purpose |
|------|------|---------|
| Wave 1 | `01-workspace-map-hardening` | Harden top-level directory classification, canonical status, and update policy |
| Wave 1 | `02-tool-and-data-indexes` | Expand tool and data indexes, including canonical data catalog facade |
| Wave 2 | `03-external-reference-map` | Create external reference map and handoff boundaries for linked systems |

**Exit Criteria:**
- A future agent can identify where project data lives without broad filesystem searching.
- Runtime data and auth/config locations are clearly separated.

## Phase 3: Slack/Notion Agent Team Integration Context

**Status:** Complete

**Goal:** Make the existing Slack/Notion agent-team work discoverable and maintainable through KnowledgeGraph planning.

**Requirements:** AGNT-01, AGNT-02, AGNT-03, AGNT-04

**Deliverables:**
- Agent-team project card in planning context.
- Runtime data map for `tools/slack-agent-team/data`.
- Config map for `tools/slack-agent-team/.env` listing keys but not values.
- Notion sync artifact notes.

### Plans

| Wave | Plan | Purpose |
|------|------|---------|
| Wave 1 | `01-agent-team-project-card` | Create detailed agent-team context artifact and project-card links |
| Wave 1 | `02-config-and-sync-artifacts` | Document config keys and Notion sync artifacts safely |
| Wave 2 | `03-integration-safety-contracts` | Add dry-run/live-write safety matrix, decisions, and phase handoff |

**Exit Criteria:**
- Agent-team path, data, and config are discoverable from KnowledgeGraph planning docs.
- Notion auth remains protected.

## Phase 4: Operating Workflow

**Status:** Complete

**Goal:** Define how KnowledgeGraph should be maintained going forward.

**Requirements:** OPS-01, OPS-02, OPS-03, OPS-04

**Deliverables:**
- Update rules for `.planning` docs.
- Conventions for new notes, tools, manifests, logs, and generated outputs.
- Next-command guidance for GSD usage in Codex.

### Plans

| Wave | Plan | Purpose |
|------|------|---------|
| Wave 1 | `01-operating-conventions` | Define intake and placement conventions |
| Wave 1 | `02-state-update-rules` | Define when project state, roadmap, requirements, and decisions update |
| Wave 2 | `03-gsd-handoff-and-closure` | Close initial roadmap and create durable handoff |

**Exit Criteria:**
- Future work can start from `.planning/STATE.md` and continue through GSD phase planning.
- Maintenance rules are explicit enough for another agent to follow.

## Phase 5: Workspace Intelligence

**Status:** Planning

**Goal:** Generate a durable, agent-readable index of KnowledgeGraph content so future agents can locate knowledge without broad filesystem searching.

**Requirements:** KG-201, KG-202, KG-203, KG-204, KG-205

**Deliverables:**
- `.planning/CONTENT-INDEX.md` — top-level index by category with freshness dates, stale artifact report, and naming conventions.
- `.planning/WORKFLOW-CONVENTIONS.md` — updated with agent transcript/output placement rule.
- `.gitignore` + git init (conditional on explicit approval).

**Plans:** 2 plans

Plans:
- [ ] 05-01-PLAN.md — Write CONTENT-INDEX.md (KG-201, KG-202, KG-203, KG-204)
- [ ] 05-02-PLAN.md — Update WORKFLOW-CONVENTIONS + git init checkpoint (KG-205)

**Exit Criteria:**
- A future agent can identify where any note, paper, script, or tool lives from CONTENT-INDEX.md.
- WORKFLOW-CONVENTIONS.md defines canonical output placement.
- Git strategy decision is recorded.

## Suggested Next Command

After starting a fresh Codex session in `C:\Users\j_car\KnowledgeGraph`, use:

```text
$gsd-execute-phase 5
```

---
*Roadmap created: 2026-04-30 after GSD baseline initialization*
*Phase 5 added: 2026-04-30*
