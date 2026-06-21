---
phase: 2
phase_name: Workspace Map
plan: 03-external-reference-map
type: execute
wave: 2
depends_on:
  - 01-workspace-map-hardening
  - 02-tool-and-data-indexes
autonomous: true
files_modified:
  - .planning/EXTERNAL-REFERENCES.md
  - .planning/INTEGRATION-CONTRACTS.md
  - .planning/ROADMAP.md
  - .planning/STATE.md
requirements:
  - MAP-04
requirements_addressed:
  - MAP-04
---

<objective>
Create a clear external reference map for linked projects and systems, especially PropertyPeek, Slack, Notion, and GitHub, without exposing credentials or writing to external systems.
</objective>

<must_haves>
<truths>
- External paths are references unless a plan explicitly scopes editing them.
- PropertyPeek Agile files are outside KnowledgeGraph and should be treated as external source references.
- Notion, Slack, and GitHub auth values must not be copied into planning docs.
- Phase 3 owns deeper Slack/Notion agent-team integration context.
</truths>
</must_haves>

<tasks>

<task id="1" type="docs">
<title>Create external reference map</title>
<read_first>
- `.planning/INTEGRATION-CONTRACTS.md`
- `.planning/DATA-REGISTRY.md`
- `.planning/TOOL-INDEX.md`
- `.planning/STATE.md`
</read_first>
<files>
- `.planning/EXTERNAL-REFERENCES.md`
</files>
<action>
Create `.planning/EXTERNAL-REFERENCES.md` with these sections:

- `PropertyPeek`
- `Slack`
- `Notion`
- `GitHub`
- `Claude/Codex Memory`
- `Rules for External References`

For PropertyPeek, include:

- `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\02 Backlog\backlog.yaml`
- `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\03 Board\Board.md`
- `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile\AGENT-ROSTER.md`

For Slack, Notion, and GitHub, document config key names and contracts only. Do not include token values.
</action>
<acceptance_criteria>
- `.planning/EXTERNAL-REFERENCES.md` exists after execution.
- `.planning/EXTERNAL-REFERENCES.md` contains `PropertyPeek`.
- `.planning/EXTERNAL-REFERENCES.md` contains `backlog.yaml`.
- `.planning/EXTERNAL-REFERENCES.md` contains `Board.md`.
- `.planning/EXTERNAL-REFERENCES.md` contains `AGENT-ROSTER.md`.
- `.planning/EXTERNAL-REFERENCES.md` contains `Do not include token values`.
</acceptance_criteria>
</task>

<task id="2" type="docs">
<title>Cross-link external references from integration contracts</title>
<read_first>
- `.planning/EXTERNAL-REFERENCES.md`
- `.planning/INTEGRATION-CONTRACTS.md`
</read_first>
<files>
- `.planning/INTEGRATION-CONTRACTS.md`
</files>
<action>
Update `.planning/INTEGRATION-CONTRACTS.md` with a short `External Reference Map` section pointing to `.planning/EXTERNAL-REFERENCES.md` as the canonical place for linked-system paths and source-of-truth boundaries.
</action>
<acceptance_criteria>
- `.planning/INTEGRATION-CONTRACTS.md` contains `## External Reference Map`.
- `.planning/INTEGRATION-CONTRACTS.md` contains `.planning/EXTERNAL-REFERENCES.md`.
- `.planning/INTEGRATION-CONTRACTS.md` contains `source-of-truth boundaries`.
</acceptance_criteria>
</task>

<task id="3" type="docs">
<title>Mark Phase 2 planned and hand off to execution</title>
<read_first>
- `.planning/ROADMAP.md`
- `.planning/STATE.md`
- `.planning/phases/02-workspace-map/01-workspace-map-hardening-PLAN.md`
- `.planning/phases/02-workspace-map/02-tool-and-data-indexes-PLAN.md`
- `.planning/phases/02-workspace-map/03-external-reference-map-PLAN.md`
</read_first>
<files>
- `.planning/ROADMAP.md`
- `.planning/STATE.md`
</files>
<action>
Update the Phase 2 section in `.planning/ROADMAP.md` with a `Plans` table listing:

- Wave 1: `01-workspace-map-hardening`
- Wave 1: `02-tool-and-data-indexes`
- Wave 2: `03-external-reference-map`

Update `.planning/STATE.md` so it states:

- Phase 2 is planned.
- Phase 2 has three execution plans.
- Next command is `$gsd-execute-phase 2`.
</action>
<acceptance_criteria>
- `.planning/ROADMAP.md` contains `01-workspace-map-hardening`.
- `.planning/ROADMAP.md` contains `02-tool-and-data-indexes`.
- `.planning/ROADMAP.md` contains `03-external-reference-map`.
- `.planning/STATE.md` contains `Phase 2 is planned`.
- `.planning/STATE.md` contains `three execution plans`.
- `.planning/STATE.md` contains `$gsd-execute-phase 2`.
</acceptance_criteria>
</task>

</tasks>

<verification>
Manual documentation verification is sufficient:

- Confirm all Phase 2 requirement IDs are covered across plans.
- Confirm external references contain paths and key names only, not credential values.
- Confirm Phase 2 handoff points to `$gsd-execute-phase 2`.
</verification>

<success_criteria>
- `MAP-04` is covered by executable work.
- Phase 2 is ready to execute in two waves.
- Phase 3 integration work has clean external-reference boundaries.
</success_criteria>
