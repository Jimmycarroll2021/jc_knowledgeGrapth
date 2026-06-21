---
phase: 3
phase_name: Slack/Notion Agent Team Integration Context
plan: 03-integration-safety-contracts
type: execute
wave: 2
depends_on:
  - 01-agent-team-project-card
  - 02-config-and-sync-artifacts
autonomous: true
files_modified:
  - .planning/INTEGRATION-CONTRACTS.md
  - .planning/DECISIONS.md
  - .planning/SCALE-REFINEMENT-BACKLOG.md
  - .planning/ROADMAP.md
  - .planning/STATE.md
requirements:
  - AGNT-01
  - AGNT-02
  - AGNT-03
  - AGNT-04
requirements_addressed:
  - AGNT-01
  - AGNT-02
  - AGNT-03
  - AGNT-04
---

<objective>
Finalize Phase 3 by documenting safety contracts, open integration decisions, and the execution handoff for Slack/Notion/GitHub/PropertyPeek operations.
</objective>

<must_haves>
<truths>
- Human approval is required for release/governance actions.
- External writes should be dry-run first unless live intent is explicit.
- Stable external IDs are required before expanding Notion/GitHub mirroring.
- Phase 3 documents contracts; it does not run Slack, Notion, GitHub, or PropertyPeek sync.
</truths>
</must_haves>

<tasks>

<task id="1" type="docs">
<title>Add dry-run/live-write safety matrix</title>
<read_first>
- `.planning/INTEGRATION-CONTRACTS.md`
- `.planning/QUALITY-GATES.md`
- `.planning/AGENT-TEAM-CONTEXT.md`
</read_first>
<files>
- `.planning/INTEGRATION-CONTRACTS.md`
</files>
<action>
Add a `Dry-Run and Live-Write Matrix` section to `.planning/INTEGRATION-CONTRACTS.md` with rows for:

- Slack messages
- Notion backlog mirror
- Notion bidirectional writeback
- GitHub issues
- PropertyPeek local Agile files

For each row specify:

- default mode
- live-write precondition
- idempotency key
- failure handling

State that Notion bidirectional writeback and PropertyPeek local file writes default to dry-run until conflict rules are approved.
</action>
<acceptance_criteria>
- `.planning/INTEGRATION-CONTRACTS.md` contains `## Dry-Run and Live-Write Matrix`.
- `.planning/INTEGRATION-CONTRACTS.md` contains `Notion bidirectional writeback`.
- `.planning/INTEGRATION-CONTRACTS.md` contains `idempotency key`.
- `.planning/INTEGRATION-CONTRACTS.md` contains `conflict rules are approved`.
</acceptance_criteria>
</task>

<task id="2" type="docs">
<title>Record integration decisions and backlog status</title>
<read_first>
- `.planning/DECISIONS.md`
- `.planning/SCALE-REFINEMENT-BACKLOG.md`
- `.planning/INTEGRATION-CONTRACTS.md`
</read_first>
<files>
- `.planning/DECISIONS.md`
- `.planning/SCALE-REFINEMENT-BACKLOG.md`
</files>
<action>
Update `.planning/DECISIONS.md` with decisions:

- Notion remains a mirror/snapshot until writeback conflict rules are approved.
- Stable external IDs are required before expanding Notion/GitHub mirroring.
- Slack may be an operational command surface, but it is not the only source of truth.

Update `.planning/SCALE-REFINEMENT-BACKLOG.md` to mark `KG-004` and `KG-005` complete after decisions and integration contracts are refined.
</action>
<acceptance_criteria>
- `.planning/DECISIONS.md` contains `Notion remains a mirror/snapshot`.
- `.planning/DECISIONS.md` contains `Stable external IDs`.
- `.planning/DECISIONS.md` contains `Slack may be an operational command surface`.
- `.planning/SCALE-REFINEMENT-BACKLOG.md` contains `[x] **KG-004`.
- `.planning/SCALE-REFINEMENT-BACKLOG.md` contains `[x] **KG-005`.
</acceptance_criteria>
</task>

<task id="3" type="docs">
<title>Mark Phase 3 planned and hand off to execution</title>
<read_first>
- `.planning/ROADMAP.md`
- `.planning/STATE.md`
- `.planning/phases/03-slack-notion-agent-team-integration-context/01-agent-team-project-card-PLAN.md`
- `.planning/phases/03-slack-notion-agent-team-integration-context/02-config-and-sync-artifacts-PLAN.md`
- `.planning/phases/03-slack-notion-agent-team-integration-context/03-integration-safety-contracts-PLAN.md`
</read_first>
<files>
- `.planning/ROADMAP.md`
- `.planning/STATE.md`
</files>
<action>
Update the Phase 3 section in `.planning/ROADMAP.md` with a `Plans` table listing:

- Wave 1: `01-agent-team-project-card`
- Wave 1: `02-config-and-sync-artifacts`
- Wave 2: `03-integration-safety-contracts`

Update `.planning/STATE.md` so it states:

- Phase 3 is planned.
- Phase 3 has three execution plans.
- Next command is `$gsd-execute-phase 3`.
</action>
<acceptance_criteria>
- `.planning/ROADMAP.md` contains `01-agent-team-project-card`.
- `.planning/ROADMAP.md` contains `02-config-and-sync-artifacts`.
- `.planning/ROADMAP.md` contains `03-integration-safety-contracts`.
- `.planning/STATE.md` contains `Phase 3 is planned`.
- `.planning/STATE.md` contains `three execution plans`.
- `.planning/STATE.md` contains `$gsd-execute-phase 3`.
</acceptance_criteria>
</task>

</tasks>

<verification>
Manual documentation verification is sufficient:

- Confirm Phase 3 requirement IDs are covered.
- Confirm no external systems were called.
- Confirm no secret values were documented.
</verification>

<success_criteria>
- Phase 3 is ready to execute in two waves.
- Integration safety boundaries are planned before any live sync expansion.
</success_criteria>
