---
phase: 3
phase_name: Slack/Notion Agent Team Integration Context
plan: 02-config-and-sync-artifacts
type: execute
wave: 1
depends_on: []
autonomous: true
files_modified:
  - .planning/CONFIG-INVENTORY.md
  - .planning/DATA-CATALOG.md
  - .planning/INTEGRATION-CONTRACTS.md
requirements:
  - AGNT-03
  - AGNT-04
requirements_addressed:
  - AGNT-03
  - AGNT-04
---

<objective>
Document agent-team configuration keys and Notion sync artifacts without exposing credential values, so auth/config is discoverable and safe.
</objective>

<must_haves>
<truths>
- `tools/slack-agent-team/.env` is the config location.
- Only env var names may be documented.
- Notion sync artifacts are runtime/generated sync state.
- Notion auth must remain protected.
- Local state is authoritative unless a controlled writeback policy says otherwise.
</truths>
</must_haves>

<tasks>

<task id="1" type="docs">
<title>Create secret-safe config inventory</title>
<read_first>
- `.planning/EXTERNAL-REFERENCES.md`
- `.planning/INTEGRATION-CONTRACTS.md`
- `.planning/TOOL-INDEX.md`
</read_first>
<files>
- `.planning/CONFIG-INVENTORY.md`
</files>
<action>
Create `.planning/CONFIG-INVENTORY.md` with sections:

- `Slack`
- `Notion`
- `GitHub`
- `OpenAI`
- `PropertyPeek`
- `Runtime`

List key names only. Include:

- `SLACK_SIGNING_SECRET`
- `SLACK_BOT_TOKEN`
- `NOTION_TOKEN`
- `NOTION_DATABASE_ID`
- `GITHUB_TOKEN`
- `GITHUB_REPO`
- `OPENAI_API_KEY`
- `DATABASE_PATH`
- `DOCS_ROOT`
- `PP_PROJECT_ROOT`
- `PP_BACKLOG_PATH`
- `PP_BOARD_PATH`
- `PP_AGENT_ROSTER_PATH`

Add the exact sentence: `This file intentionally lists key names only, never secret values.`
</action>
<acceptance_criteria>
- `.planning/CONFIG-INVENTORY.md` exists after execution.
- `.planning/CONFIG-INVENTORY.md` contains `This file intentionally lists key names only, never secret values.`
- `.planning/CONFIG-INVENTORY.md` contains `NOTION_TOKEN`.
- `.planning/CONFIG-INVENTORY.md` contains `SLACK_BOT_TOKEN`.
- `.planning/CONFIG-INVENTORY.md` contains `PP_BACKLOG_PATH`.
</acceptance_criteria>
</task>

<task id="2" type="docs">
<title>Classify Notion sync artifacts</title>
<read_first>
- `.planning/DATA-CATALOG.md`
- `.planning/DATA-REGISTRY.md`
- `.planning/INTEGRATION-CONTRACTS.md`
</read_first>
<files>
- `.planning/DATA-CATALOG.md`
- `.planning/INTEGRATION-CONTRACTS.md`
</files>
<action>
Update `.planning/DATA-CATALOG.md` and `.planning/INTEGRATION-CONTRACTS.md` so Notion artifacts are explicitly classified:

- `tools/slack-agent-team/data/propertypeek-agile-notion-manifest.json` is runtime sync state.
- `tools/slack-agent-team/data/propertypeek-agile-bidirectional-report.json` is generated sync report/evidence.
- Notion is a mirror/snapshot unless writeback is explicitly approved.
- Bidirectional writeback defaults to dry-run until conflict rules are formalized.
</action>
<acceptance_criteria>
- `.planning/DATA-CATALOG.md` contains `propertypeek-agile-notion-manifest.json`.
- `.planning/DATA-CATALOG.md` contains `propertypeek-agile-bidirectional-report.json`.
- `.planning/INTEGRATION-CONTRACTS.md` contains `mirror/snapshot`.
- `.planning/INTEGRATION-CONTRACTS.md` contains `Bidirectional writeback defaults to dry-run`.
</acceptance_criteria>
</task>

<task id="3" type="docs">
<title>Document Notion schema placeholders</title>
<read_first>
- `.planning/INTEGRATION-CONTRACTS.md`
- `.planning/CONFIG-INVENTORY.md`
</read_first>
<files>
- `.planning/INTEGRATION-CONTRACTS.md`
</files>
<action>
Update `.planning/INTEGRATION-CONTRACTS.md` so the Notion section lists required schema fields by name:

- `Title`
- `Status`
- `Task ID`
- `Source Thread`
- `Agent`

Also state that exact property names must be confirmed against the Notion database before live writes are expanded.
</action>
<acceptance_criteria>
- `.planning/INTEGRATION-CONTRACTS.md` contains `Task ID`.
- `.planning/INTEGRATION-CONTRACTS.md` contains `Source Thread`.
- `.planning/INTEGRATION-CONTRACTS.md` contains `Agent`.
- `.planning/INTEGRATION-CONTRACTS.md` contains `exact property names must be confirmed`.
</acceptance_criteria>
</task>

</tasks>

<verification>
Manual documentation verification is sufficient:

- Confirm env key names are present and no values are present.
- Confirm Notion sync artifacts are classified separately from auth.
- Confirm live write expansion remains gated.
</verification>

<success_criteria>
- `AGNT-03` and `AGNT-04` are covered by executable work.
- Notion config and sync artifact handling are safe and discoverable.
</success_criteria>
