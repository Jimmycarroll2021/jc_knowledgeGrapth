---
phase: 4
phase_name: Operating Workflow
plan: 02-state-update-rules
type: execute
wave: 1
depends_on: []
autonomous: true
files_modified:
  - .planning/UPDATE-RULES.md
  - .planning/STATE.md
  - .planning/PROJECT.md
requirements:
  - OPS-03
requirements_addressed:
  - OPS-03
---

<objective>
Define when and how `.planning/PROJECT.md`, `.planning/STATE.md`, and `.planning/ROADMAP.md` should be updated.
</objective>

<tasks>

<task id="1" type="docs">
<read_first>
- `.planning/PROJECT.md`
- `.planning/STATE.md`
- `.planning/ROADMAP.md`
- `.planning/DECISIONS.md`
</read_first>
<files>
- `.planning/UPDATE-RULES.md`
- `.planning/STATE.md`
- `.planning/PROJECT.md`
</files>
<action>
Create `.planning/UPDATE-RULES.md` with update triggers for project identity, phase status, requirements, roadmap plans, decisions, indexes, contracts, and summaries. Add references to `.planning/UPDATE-RULES.md` from `.planning/STATE.md` and `.planning/PROJECT.md`.
</action>
<acceptance_criteria>
- `.planning/UPDATE-RULES.md` contains `## Update Triggers`.
- `.planning/UPDATE-RULES.md` contains `.planning/PROJECT.md`.
- `.planning/UPDATE-RULES.md` contains `.planning/STATE.md`.
- `.planning/UPDATE-RULES.md` contains `.planning/ROADMAP.md`.
- `.planning/STATE.md` contains `.planning/UPDATE-RULES.md`.
- `.planning/PROJECT.md` contains `.planning/UPDATE-RULES.md`.
</acceptance_criteria>
</task>

</tasks>

<verification>
Manual documentation verification only.
</verification>

<success_criteria>
- `OPS-03` has executable documentation coverage.
</success_criteria>
