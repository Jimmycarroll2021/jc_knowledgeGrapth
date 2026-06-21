---
phase: 1
phase_name: GSD Planning Foundation
plan: 01-foundation-consistency
type: execute
wave: 1
depends_on: []
autonomous: true
files_modified:
  - .planning/PROJECT.md
  - .planning/REQUIREMENTS.md
  - .planning/STATE.md
  - .planning/DECISIONS.md
  - .planning/QUALITY-GATES.md
requirements:
  - PLAN-01
  - PLAN-02
  - PLAN-03
  - PLAN-04
requirements_addressed:
  - PLAN-01
  - PLAN-02
  - PLAN-03
  - PLAN-04
---

<objective>
Harden the Phase 1 GSD planning foundation so KnowledgeGraph has internally consistent project context, requirements, state, decisions, and quality gates.
</objective>

<must_haves>
<truths>
- KnowledgeGraph is both a local knowledge vault and a project control plane.
- `.planning` is the canonical operating layer for GSD project state.
- `tools/slack-agent-team` is a first-class indexed tool, but Phase 1 does not modify its code or runtime data.
- Secrets stay in `.env` or credential stores; planning docs list env var names only.
- Git operations are out of scope unless explicitly requested.
</truths>
</must_haves>

<tasks>

<task id="1" type="docs">
<title>Normalize core project context</title>
<read_first>
- `.planning/PROJECT.md`
- `.planning/KICKOFF.md`
- `.planning/WORKSPACE-MAP.md`
- `.planning/TOOL-INDEX.md`
- `.planning/DATA-REGISTRY.md`
</read_first>
<files>
- `.planning/PROJECT.md`
</files>
<action>
Update `.planning/PROJECT.md` so it explicitly states:

- KnowledgeGraph is both a local knowledge vault and a project control plane.
- `.planning` is the canonical GSD operating layer.
- `tools/slack-agent-team` is a first-class tool project.
- `tools/slack-agent-team/data/agent_team.db` is runtime state, not planning source.
- `tools/slack-agent-team/.env` is config/secrets; only key names may be documented.
- Phase 1 scope is planning-foundation hardening only.
</action>
<acceptance_criteria>
- `.planning/PROJECT.md` contains `local knowledge vault and project control plane`.
- `.planning/PROJECT.md` contains `.planning` and `canonical GSD operating layer`.
- `.planning/PROJECT.md` contains `tools/slack-agent-team`.
- `.planning/PROJECT.md` contains `agent_team.db`.
- `.planning/PROJECT.md` contains `.env` and `key names`.
</acceptance_criteria>
</task>

<task id="2" type="docs">
<title>Make Phase 1 requirement status explicit</title>
<read_first>
- `.planning/REQUIREMENTS.md`
- `.planning/ROADMAP.md`
- `.planning/KICKOFF.md`
- `.planning/STATE.md`
</read_first>
<files>
- `.planning/REQUIREMENTS.md`
</files>
<action>
Update `.planning/REQUIREMENTS.md` to show Phase 1 covers `PLAN-01`, `PLAN-02`, `PLAN-03`, and `PLAN-04`. Add a short `Phase 1 Evidence` section listing the concrete artifacts that satisfy the planning foundation:

- `.planning/PROJECT.md`
- `.planning/config.json`
- `.planning/STATE.md`
- `.planning/ROADMAP.md`
- `.planning/REQUIREMENTS.md`
- `.planning/KICKOFF.md`
- `.planning/AGENT-OPERATING-MODEL.md`
- `.planning/QUALITY-GATES.md`
- `.planning/SCALE-REFINEMENT-BACKLOG.md`

Do not mark later phase requirements complete.
</action>
<acceptance_criteria>
- `.planning/REQUIREMENTS.md` contains `## Phase 1 Evidence`.
- `.planning/REQUIREMENTS.md` contains `PLAN-01`.
- `.planning/REQUIREMENTS.md` contains `PLAN-02`.
- `.planning/REQUIREMENTS.md` contains `PLAN-03`.
- `.planning/REQUIREMENTS.md` contains `PLAN-04`.
- `.planning/REQUIREMENTS.md` contains `.planning/KICKOFF.md`.
- `.planning/REQUIREMENTS.md` contains `.planning/AGENT-OPERATING-MODEL.md`.
</acceptance_criteria>
</task>

<task id="3" type="docs">
<title>Strengthen planning safety gates</title>
<read_first>
- `.planning/QUALITY-GATES.md`
- `.planning/INTEGRATION-CONTRACTS.md`
- `.planning/DATA-REGISTRY.md`
- `.planning/DECISIONS.md`
</read_first>
<files>
- `.planning/QUALITY-GATES.md`
- `.planning/DECISIONS.md`
</files>
<action>
Update `.planning/QUALITY-GATES.md` and `.planning/DECISIONS.md` to make these rules explicit:

- Secret values must not appear in planning docs or chat.
- Runtime databases must be backed up before migration or cleanup.
- External Notion/GitHub writes should default to dry-run unless live write intent is explicit.
- Moving or deleting existing data requires explicit approval.
- Root git/versioning remains an open decision, not an assumed action.
</action>
<acceptance_criteria>
- `.planning/QUALITY-GATES.md` contains `Secret values must not appear`.
- `.planning/QUALITY-GATES.md` contains `Runtime databases`.
- `.planning/QUALITY-GATES.md` contains `dry-run`.
- `.planning/DECISIONS.md` contains `root git`.
- `.planning/DECISIONS.md` contains `Moving or deleting existing data`.
</acceptance_criteria>
</task>

</tasks>

<verification>
Manual verification is sufficient for this documentation-only plan:

- Confirm all acceptance criteria strings are present in the listed files.
- Confirm no token-looking values were added.
- Confirm no files outside `.planning` were modified.
</verification>

<success_criteria>
- `PLAN-01`, `PLAN-02`, `PLAN-03`, and `PLAN-04` remain covered by the planning foundation.
- Core planning docs agree on KnowledgeGraph identity and scope.
- Secret handling and runtime data safety are explicit.
</success_criteria>
