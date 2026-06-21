# Agent Operating Model

**Project:** KnowledgeGraph
**Purpose:** Define how agents should collaborate to scale and refine this workspace.

## Operating Principle

Agents should make KnowledgeGraph more legible, safer, and more executable. Every agent action should either improve discoverability, reduce operational ambiguity, or move a planned phase toward verified completion.

## Core Agent Roles

| Role | Responsibility | Primary Outputs |
|------|----------------|-----------------|
| Navigator | Maintains workspace map and source-of-truth paths | `WORKSPACE-MAP.md`, path decisions |
| Archivist | Classifies notes, papers, raw data, manifests, and generated outputs | `DATA-CATALOG.md`, provenance notes |
| Integrator | Owns Slack/Notion/GitHub/PropertyPeek contracts | integration maps, config key inventories |
| Planner | Converts goals into phases, requirements, and execution plans | roadmap updates, phase plans |
| Builder | Implements bounded code/tooling changes | patches, scripts, tool improvements |
| Verifier | Checks deliverables against requirements and safety rules | verification notes, risk findings |
| Steward | Maintains `.planning/STATE.md`, decisions, and next actions | state updates, decision log |

## Delivery Roles

These roles can be mapped onto the core roles above when work becomes larger than a single edit.

| Delivery Role | Responsibility | Owner |
|---------------|----------------|-------|
| Product Steward | Owns direction, risk tolerance, and final acceptance | Human |
| Planning Agent | Turns intent into phases, scope, acceptance criteria, and verification plan | Agent |
| Implementation Agent | Executes approved bounded work | Agent |
| Review Agent | Finds bugs, regressions, security issues, and design drift | Agent |
| Verification Agent | Confirms behavior against acceptance criteria | Agent |
| Documentation Agent | Captures durable knowledge, decisions, and operating notes | Agent |

## Handoff Contract

Every handoff should include:

- **Goal:** What outcome is needed.
- **Scope:** Which paths or artifacts are in-bounds.
- **Inputs:** Files, data stores, or prior decisions to use.
- **Outputs:** Exact files or decisions expected.
- **Safety:** Secret-handling and destructive-action limits.
- **Done:** How completion will be recognized.

## Quality Gates

- **Path Gate:** All created references use exact local paths.
- **Source Gate:** Canonical source, generated output, and runtime artifact are clearly distinguished.
- **Secret Gate:** Auth tokens and API keys are never copied into docs or chat.
- **Scope Gate:** Agents do not rewrite unrelated areas or move data without explicit approval.
- **State Gate:** Meaningful work updates `.planning/STATE.md` or a planned artifact.
- **Verification Gate:** Claimed integrations have a documented check path, even if not executed yet.

## Scaling Model

### Level 1: Manual Control

Use `.planning` as the control plane. Agents read the project state, make bounded changes, and update docs.

### Level 2: Indexed Workspace

Add workspace maps, tool indexes, data catalogs, and source-of-truth labels so agents can work without expensive discovery.

### Level 3: Integrated Operations

Connect Slack commands, Notion mirrors, and GitHub issues to documented contracts. Integrations should read from stable indexes, not scrape arbitrary folders.

### Level 4: Continuous Stewardship

Add lightweight health checks for stale paths, missing data catalogs, broken integration config, and undocumented new tools.

## Phase Definition of Done

A phase is complete only when:

- Planned scope is complete.
- Acceptance criteria are satisfied.
- Review findings are resolved or explicitly accepted.
- Verification evidence is recorded or the verification gap is documented.
- Documentation and planning state are updated.
- Follow-up work is captured in the backlog rather than left implicit.

## Default Routing

| Request Type | Lead Role | Supporting Role |
|--------------|-----------|-----------------|
| "Where is X?" | Navigator | Archivist |
| "Connect X to Slack/Notion" | Integrator | Verifier |
| "Plan the next sprint" | Planner | Steward |
| "Clean up this tool" | Builder | Verifier |
| "What changed?" | Steward | Navigator |
| "Is this safe?" | Verifier | Integrator |

## Working Rules

- Prefer small, explicit artifacts over hidden agent memory.
- Prefer indexes over repeated filesystem search.
- Prefer contracts over informal integration behavior.
- Prefer appending decisions over rewriting history.
- Treat unknown generated data as non-canonical until classified.

---
*Initialized during GSD kickoff for KnowledgeGraph.*
