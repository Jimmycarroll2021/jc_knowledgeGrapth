---
phase: 2
phase_name: Workspace Map
plan: 01-workspace-map-hardening
type: execute
wave: 1
depends_on: []
autonomous: true
files_modified:
  - .planning/WORKSPACE-MAP.md
  - .planning/STATE.md
requirements:
  - MAP-01
requirements_addressed:
  - MAP-01
---

<objective>
Harden `.planning/WORKSPACE-MAP.md` into the authoritative top-level map for KnowledgeGraph so future agents can identify directory purpose, classification, ownership, and update policy without broad filesystem search.
</objective>

<must_haves>
<truths>
- KnowledgeGraph is both a local knowledge vault and a project control plane.
- Phase 2 maps existing structure; it does not move, delete, or rewrite existing workspace data.
- Unknown or temporary areas should be classified as `Unclassified` or `Temp` rather than cleaned up during this phase.
- Secret values must not appear in mapping docs.
</truths>
</must_haves>

<tasks>

<task id="1" type="docs">
<title>Make top-level directory classification explicit</title>
<read_first>
- `.planning/WORKSPACE-MAP.md`
- `.planning/DATA-REGISTRY.md`
- `.planning/QUALITY-GATES.md`
</read_first>
<files>
- `.planning/WORKSPACE-MAP.md`
</files>
<action>
Update `.planning/WORKSPACE-MAP.md` so every known top-level area has these fields in a table:

- `Area`
- `Classification`
- `Purpose`
- `Canonical Status`
- `Update Policy`

Use these exact canonical status values where appropriate:

- `Canonical`
- `Generated`
- `Runtime`
- `Config`
- `Temp`
- `External Reference`
- `Unclassified`

Do not classify unknown temp or remote-access artifacts as safe to delete. Mark them `Unclassified` or `Temp` with `Requires explicit approval before cleanup`.
</action>
<acceptance_criteria>
- `.planning/WORKSPACE-MAP.md` contains `Canonical Status`.
- `.planning/WORKSPACE-MAP.md` contains `Update Policy`.
- `.planning/WORKSPACE-MAP.md` contains `Requires explicit approval before cleanup`.
- `.planning/WORKSPACE-MAP.md` contains `Unclassified`.
- `.planning/WORKSPACE-MAP.md` contains `Temp`.
</acceptance_criteria>
</task>

<task id="2" type="docs">
<title>Add operational entrypoints and source-of-truth notes</title>
<read_first>
- `.planning/WORKSPACE-MAP.md`
- `.planning/OPERATING-RUNBOOK.md`
- `.planning/PROJECT.md`
</read_first>
<files>
- `.planning/WORKSPACE-MAP.md`
</files>
<action>
Add a `Source-of-Truth Notes` section to `.planning/WORKSPACE-MAP.md` that states:

- `.planning` is canonical for project control state.
- `raw`, `papers`, and similar source folders are source/reference material.
- `concepts`, `paper-notes`, `algorithms`, `people`, and similar notes are compiled knowledge.
- `tools` contains active or candidate tool projects.
- `tools/slack-agent-team/data` is runtime/generated state, not planning source.
- External PropertyPeek paths are references and should not be edited as part of Phase 2 mapping unless a later plan explicitly scopes that work.
</action>
<acceptance_criteria>
- `.planning/WORKSPACE-MAP.md` contains `## Source-of-Truth Notes`.
- `.planning/WORKSPACE-MAP.md` contains `.planning` and `project control state`.
- `.planning/WORKSPACE-MAP.md` contains `compiled knowledge`.
- `.planning/WORKSPACE-MAP.md` contains `tools/slack-agent-team/data`.
- `.planning/WORKSPACE-MAP.md` contains `External PropertyPeek paths`.
</acceptance_criteria>
</task>

<task id="3" type="docs">
<title>Record Phase 2 mapping focus in state</title>
<read_first>
- `.planning/STATE.md`
- `.planning/ROADMAP.md`
- `.planning/WORKSPACE-MAP.md`
</read_first>
<files>
- `.planning/STATE.md`
</files>
<action>
Update `.planning/STATE.md` so it states Phase 2 is focused on Workspace Map hardening and that the first plan is `01-workspace-map-hardening`.
</action>
<acceptance_criteria>
- `.planning/STATE.md` contains `Phase 2`.
- `.planning/STATE.md` contains `Workspace Map hardening`.
- `.planning/STATE.md` contains `01-workspace-map-hardening`.
</acceptance_criteria>
</task>

</tasks>

<verification>
Manual documentation verification is sufficient:

- Confirm all acceptance criteria strings exist.
- Confirm no existing data was moved or deleted.
- Confirm no secret values were added.
</verification>

<success_criteria>
- `MAP-01` is covered by an executable plan.
- Workspace mapping standards are explicit enough for future agents to maintain.
</success_criteria>
