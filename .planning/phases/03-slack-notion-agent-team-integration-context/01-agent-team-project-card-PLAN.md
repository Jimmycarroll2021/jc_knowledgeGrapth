---
phase: 3
phase_name: Slack/Notion Agent Team Integration Context
plan: 01-agent-team-project-card
type: execute
wave: 1
depends_on: []
autonomous: true
files_modified:
  - .planning/TOOL-INDEX.md
  - .planning/AGENT-TEAM-CONTEXT.md
  - .planning/STATE.md
requirements:
  - AGNT-01
  - AGNT-02
requirements_addressed:
  - AGNT-01
  - AGNT-02
---

<objective>
Promote `tools/slack-agent-team` into a complete project card and context artifact so future agents can understand its purpose, entrypoints, local data, generated outputs, and operational role without rediscovery.
</objective>

<must_haves>
<truths>
- `tools/slack-agent-team` is the active Slack-operated AI agent control plane.
- It receives Slack `/agent` commands and routes to specialist agents.
- Local SQLite persistence is the first durable write before optional Notion or GitHub writes.
- `tools/slack-agent-team/data/agent_team.db` is runtime state and must not be modified by documentation work.
- `tools/slack-agent-team/.env` contains config/secrets and must be referenced by path and key names only.
</truths>
</must_haves>

<tasks>

<task id="1" type="docs">
<title>Create agent-team context artifact</title>
<read_first>
- `.planning/TOOL-INDEX.md`
- `.planning/INTEGRATION-CONTRACTS.md`
- `.planning/DATA-CATALOG.md`
- `.planning/EXTERNAL-REFERENCES.md`
</read_first>
<files>
- `.planning/AGENT-TEAM-CONTEXT.md`
</files>
<action>
Create `.planning/AGENT-TEAM-CONTEXT.md` with these sections:

- `Purpose`
- `Local Path`
- `Runtime Topology`
- `Slack Command Surface`
- `Agent Roster`
- `Persistence`
- `Generated Outputs`
- `PropertyPeek Mode`
- `Known Gaps`
- `Safe Operating Rules`

Include exact references:

- `C:\Users\j_car\KnowledgeGraph\tools\slack-agent-team`
- `tools/slack-agent-team/data/agent_team.db`
- `tools/slack-agent-team/data/docs`
- `tools/slack-agent-team/.env`

Do not include secret values.
</action>
<acceptance_criteria>
- `.planning/AGENT-TEAM-CONTEXT.md` exists after execution.
- `.planning/AGENT-TEAM-CONTEXT.md` contains `Slack Command Surface`.
- `.planning/AGENT-TEAM-CONTEXT.md` contains `Agent Roster`.
- `.planning/AGENT-TEAM-CONTEXT.md` contains `PropertyPeek Mode`.
- `.planning/AGENT-TEAM-CONTEXT.md` contains `tools/slack-agent-team/data/agent_team.db`.
- `.planning/AGENT-TEAM-CONTEXT.md` contains `Do not include secret values`.
</acceptance_criteria>
</task>

<task id="2" type="docs">
<title>Upgrade tool index with project-card fields</title>
<read_first>
- `.planning/TOOL-INDEX.md`
- `.planning/AGENT-TEAM-CONTEXT.md`
</read_first>
<files>
- `.planning/TOOL-INDEX.md`
</files>
<action>
Update `tools/slack-agent-team` in `.planning/TOOL-INDEX.md` so it points to `.planning/AGENT-TEAM-CONTEXT.md` as the detailed project card, and explicitly records:

- Local app port `8088`.
- Main runtime DB path.
- Docs/transcript output path.
- Slack command `/agent`.
- PropertyPeek smoke command `/agent propertypeek smoke`.
- Known limitation: exact health-check command still needs finalization.
</action>
<acceptance_criteria>
- `.planning/TOOL-INDEX.md` contains `.planning/AGENT-TEAM-CONTEXT.md`.
- `.planning/TOOL-INDEX.md` contains `8088`.
- `.planning/TOOL-INDEX.md` contains `/agent propertypeek smoke`.
- `.planning/TOOL-INDEX.md` contains `health-check command still needs finalization`.
</acceptance_criteria>
</task>

<task id="3" type="docs">
<title>Record Phase 3 focus in state</title>
<read_first>
- `.planning/STATE.md`
- `.planning/ROADMAP.md`
- `.planning/AGENT-TEAM-CONTEXT.md`
</read_first>
<files>
- `.planning/STATE.md`
</files>
<action>
Update `.planning/STATE.md` so it states Phase 3 is focused on Slack/Notion Agent Team Integration Context and the first plan is `01-agent-team-project-card`.
</action>
<acceptance_criteria>
- `.planning/STATE.md` contains `Phase 3`.
- `.planning/STATE.md` contains `Slack/Notion Agent Team Integration Context`.
- `.planning/STATE.md` contains `01-agent-team-project-card`.
</acceptance_criteria>
</task>

</tasks>

<verification>
Manual documentation verification is sufficient:

- Confirm all acceptance criteria strings exist.
- Confirm no `.env` values are copied.
- Confirm no files outside `.planning` are modified.
</verification>

<success_criteria>
- `AGNT-01` and `AGNT-02` are covered by executable work.
- Agent-team context is discoverable from `.planning`.
</success_criteria>
