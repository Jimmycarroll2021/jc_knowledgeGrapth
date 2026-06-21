---
phase: 4
phase_name: Operating Workflow
plan: 01-operating-conventions
type: execute
wave: 1
depends_on: []
autonomous: true
files_modified:
  - .planning/WORKFLOW-CONVENTIONS.md
  - .planning/OPERATING-RUNBOOK.md
requirements:
  - OPS-01
  - OPS-02
requirements_addressed:
  - OPS-01
  - OPS-02
---

<objective>
Define repeatable conventions for adding notes, tools, manifests, generated outputs, and project data to KnowledgeGraph.
</objective>

<tasks>

<task id="1" type="docs">
<read_first>
- `.planning/OPERATING-RUNBOOK.md`
- `.planning/DATA-CATALOG.md`
- `.planning/TOOL-INDEX.md`
</read_first>
<files>
- `.planning/WORKFLOW-CONVENTIONS.md`
- `.planning/OPERATING-RUNBOOK.md`
</files>
<action>
Create `.planning/WORKFLOW-CONVENTIONS.md` with sections for new source material, compiled notes, tools, runtime data, generated outputs, manifests/logs, external references, and temp/unclassified artifacts. Cross-link it from `.planning/OPERATING-RUNBOOK.md`.
</action>
<acceptance_criteria>
- `.planning/WORKFLOW-CONVENTIONS.md` contains `## New Source Material`.
- `.planning/WORKFLOW-CONVENTIONS.md` contains `## New Tool Intake`.
- `.planning/WORKFLOW-CONVENTIONS.md` contains `## Generated Outputs`.
- `.planning/OPERATING-RUNBOOK.md` contains `.planning/WORKFLOW-CONVENTIONS.md`.
</acceptance_criteria>
</task>

</tasks>

<verification>
Manual documentation verification only.
</verification>

<success_criteria>
- `OPS-01` and `OPS-02` have executable documentation coverage.
</success_criteria>
