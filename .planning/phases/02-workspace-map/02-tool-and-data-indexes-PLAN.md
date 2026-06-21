---
phase: 2
phase_name: Workspace Map
plan: 02-tool-and-data-indexes
type: execute
wave: 1
depends_on: []
autonomous: true
files_modified:
  - .planning/TOOL-INDEX.md
  - .planning/DATA-REGISTRY.md
  - .planning/DATA-CATALOG.md
  - .planning/SCALE-REFINEMENT-BACKLOG.md
requirements:
  - MAP-02
  - MAP-03
requirements_addressed:
  - MAP-02
  - MAP-03
---

<objective>
Make tool projects, runtime data, generated artifacts, manifests, and config locations discoverable through stable `.planning` indexes.
</objective>

<must_haves>
<truths>
- `tools/slack-agent-team` is the known active tool project.
- `tools/slack-agent-team/.env` may be documented by path and key names only.
- `tools/slack-agent-team/data/agent_team.db` is runtime state.
- `.planning/DATA-REGISTRY.md` already exists; `.planning/DATA-CATALOG.md` should either be created as the canonical data catalog or clearly redirect to the registry.
- Phase 2 should not inspect or print secret values.
</truths>
</must_haves>

<tasks>

<task id="1" type="docs">
<title>Expand tool index for active and candidate tools</title>
<read_first>
- `.planning/TOOL-INDEX.md`
- `.planning/INTEGRATION-CONTRACTS.md`
- `.planning/DATA-REGISTRY.md`
</read_first>
<files>
- `.planning/TOOL-INDEX.md`
</files>
<action>
Update `.planning/TOOL-INDEX.md` so each indexed tool or candidate tool has:

- `Status`
- `Purpose`
- `Path`
- `Entrypoint`
- `Config`
- `Data`
- `Logs/Outputs`
- `Secret Policy`
- `Health Check`
- `Known Risks`

For `tools/slack-agent-team`, include:

- Entrypoint: `.\scripts\start-dev.ps1`
- Config: `tools/slack-agent-team/.env`
- Data: `tools/slack-agent-team/data`
- Main database: `tools/slack-agent-team/data/agent_team.db`
- Logs/outputs: `tools/slack-agent-team/data/docs`
- Health check: `dashboard/server health endpoint or local app status page, exact command to be finalized`
</action>
<acceptance_criteria>
- `.planning/TOOL-INDEX.md` contains `Health Check`.
- `.planning/TOOL-INDEX.md` contains `Known Risks`.
- `.planning/TOOL-INDEX.md` contains `.\scripts\start-dev.ps1`.
- `.planning/TOOL-INDEX.md` contains `tools/slack-agent-team/data/agent_team.db`.
- `.planning/TOOL-INDEX.md` contains `tools/slack-agent-team/data/docs`.
</acceptance_criteria>
</task>

<task id="2" type="docs">
<title>Create canonical data catalog facade</title>
<read_first>
- `.planning/DATA-REGISTRY.md`
- `.planning/WORKSPACE-MAP.md`
- `.planning/QUALITY-GATES.md`
</read_first>
<files>
- `.planning/DATA-CATALOG.md`
- `.planning/DATA-REGISTRY.md`
</files>
<action>
Create `.planning/DATA-CATALOG.md` as the canonical data catalog for future GSD work. It should preserve the current data classes from `.planning/DATA-REGISTRY.md` and include:

- `Canonical Sources`
- `Compiled Knowledge`
- `Runtime State`
- `Generated Outputs`
- `Config and Secrets`
- `Manifests and Logs`
- `External References`
- `Temp and Unclassified`

Update `.planning/DATA-REGISTRY.md` with a short note near the top:

`Canonical catalog: see .planning/DATA-CATALOG.md`
</action>
<acceptance_criteria>
- `.planning/DATA-CATALOG.md` exists after execution.
- `.planning/DATA-CATALOG.md` contains `Canonical Sources`.
- `.planning/DATA-CATALOG.md` contains `Runtime State`.
- `.planning/DATA-CATALOG.md` contains `Config and Secrets`.
- `.planning/DATA-CATALOG.md` contains `External References`.
- `.planning/DATA-REGISTRY.md` contains `Canonical catalog: see .planning/DATA-CATALOG.md`.
</acceptance_criteria>
</task>

<task id="3" type="docs">
<title>Reflect completed P0 index work in refinement backlog</title>
<read_first>
- `.planning/SCALE-REFINEMENT-BACKLOG.md`
- `.planning/WORKSPACE-MAP.md`
- `.planning/TOOL-INDEX.md`
- `.planning/DATA-CATALOG.md`
- `.planning/DECISIONS.md`
- `.planning/INTEGRATION-CONTRACTS.md`
</read_first>
<files>
- `.planning/SCALE-REFINEMENT-BACKLOG.md`
</files>
<action>
Update `.planning/SCALE-REFINEMENT-BACKLOG.md` so `KG-001`, `KG-002`, and `KG-003` can be marked complete once their artifacts are updated. Keep `KG-004` and `KG-005` available for Phase 3 refinement unless they are already clearly satisfied by existing docs.
</action>
<acceptance_criteria>
- `.planning/SCALE-REFINEMENT-BACKLOG.md` contains `KG-001`.
- `.planning/SCALE-REFINEMENT-BACKLOG.md` contains `KG-002`.
- `.planning/SCALE-REFINEMENT-BACKLOG.md` contains `KG-003`.
- `.planning/SCALE-REFINEMENT-BACKLOG.md` contains `Phase 3`.
</acceptance_criteria>
</task>

</tasks>

<verification>
Manual documentation verification is sufficient:

- Confirm data catalog exists.
- Confirm tool index has entrypoint/config/data/output/health/risk fields.
- Confirm no `.env` values or token-looking strings were added.
</verification>

<success_criteria>
- `MAP-02` and `MAP-03` are covered by executable work.
- Tool and data discovery no longer depends on broad local search.
</success_criteria>
