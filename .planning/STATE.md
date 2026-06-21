



























﻿# State: KnowledgeGraph

**Updated:** 2026-05-04
**Project Reference:** `.planning/PROJECT.md`

## Current Focus

KnowledgeGraph is now being productized around a mandatory PII Redactor firewall for AI Knowledge Graph and RAG ingestion in regulated environments. The PII Redactor lives at `C:\Users\j_car\KnowledgeGraph\tools\pii-redactor` and is now the pre-ingestion gate for raw documents before they enter KnowledgeGraph, graph storage, vector storage, or downstream RAG/agent workflows.

Migration prep is staged for moving the full workspace to a GPU machine via USB. Migration scripts and checklists live under `C:\Users\j_car\KnowledgeGraph\migration`.

## Current Phase

Phase 5: PII Redactor KG/RAG Firewall Productization

**Planning status:** Productization implementation in progress

**Primary objective:** Deliver a self-hosted, evidence-producing PII Redactor for AI Knowledge Graph and RAG ingestion at speed, scale, and high recall.

**Current implementation status:**

- Policy profiles added for KG/RAG default, healthcare high recall, legal review, and logs low noise.
- CLI added for redact, ingest, gate, and evidence workflows.
- Secure KnowledgeGraph wrapper added so source registration can run through redaction before ingestion.
- KG/RAG firewall documentation added.
- Production gate evidence-pack generation hook added.
- Production readiness report updated to reflect KG/RAG firewall positioning.
- Post-productization validation passed on 2026-05-04.
- Secure KnowledgeGraph wrapper smoke passed and registered disposable source `SRC-015` through a redacted path.
- Direct source registration now requires redacted paths by default; raw registration requires explicit `-AllowRaw`.
- Migration kit created with export, inventory, restore, and GPU validation scripts.
- Migration README and full human index created.
- Direct Ethernet migration scripts created and source SMB share opened at `\\192.168.100.2\KnowledgeGraphMig`.
- Local migration inventory generated: `migration\LOCAL-MIGRATION-INVENTORY.json` with 3,912 files and 6,210,004,666 bytes.

**Latest known validation baseline before the productization edits:**

- Expanded autonomous registry deterministic gate passed across 48,758 documents and 14 fixture families.
- Encrypted audit expanded registry gate passed.
- Real Qwen quick expanded registry gate passed.
- Final full production gate passed at `tools\pii-redactor\scale-tests\runs\20260504-production-gate-final-1`.
- Docker image and authenticated container smoke passed for `pii-redactor-api:prod-hardening`.

**Validation note:** Post-productization validation has now passed. Latest passing full gate is `tools\pii-redactor\scale-tests\runs\20260504-production-gate-kg-rag-productization-4`.

**Key product artifacts:**

- `tools\pii-redactor\pii_redactor\cli.py`
- `tools\pii-redactor\pii_redactor\policies.py`
- `tools\pii-redactor\docs\KG_RAG_FIREWALL.md`
- `tools\pii-redactor\docs\KG_RAG_PRODUCTIZATION_VALIDATION_20260504.md`
- `tools\pii-redactor\docs\OLLAMA_DOCKER_DEPLOYMENT.md`
- `tools\pii-redactor\docs\PRODUCTION_OPERATOR_CHECKLIST.md`
- `tools\pii-redactor\docs\PRODUCTION_READINESS_REPORT.md`
- `migration\MIGRATION_PLAN.md`
- `migration\README.md`
- `migration\FULL_INDEX.md`
- `migration\GPU_MACHINE_CHECKLIST.md`
- `migration\export-knowledgegraph.ps1`
- `migration\inventory.ps1`
- `migration\restore-on-gpu-machine.ps1`
- `migration\ethernet-source-open-share.ps1`
- `migration\ethernet-target-pull.ps1`
- `migration\ethernet-close-share.ps1`
- `migration\ethernet-static-ip-notes.md`
- `scripts\register-source-secure.ps1`
- `tools\pii-redactor\scale-tests\run_production_gate.py`

**Next command:** Pull from the GPU machine over Ethernet using `\\192.168.100.2\KnowledgeGraphMig`, then run GPU restore checks and production gate.

## Prior Completed Phases

**Phase 1 execution summaries:**

- `.planning/phases/01-gsd-planning-foundation/01-foundation-consistency-SUMMARY.md`
- `.planning/phases/01-gsd-planning-foundation/02-execution-readiness-SUMMARY.md`

**Phase 2 plans:**

- `.planning/phases/02-workspace-map/01-workspace-map-hardening-PLAN.md`
- `.planning/phases/02-workspace-map/02-tool-and-data-indexes-PLAN.md`
- `.planning/phases/02-workspace-map/03-external-reference-map-PLAN.md`

**Phase 2 execution summaries:**

- `.planning/phases/02-workspace-map/01-workspace-map-hardening-SUMMARY.md`
- `.planning/phases/02-workspace-map/02-tool-and-data-indexes-SUMMARY.md`
- `.planning/phases/02-workspace-map/03-external-reference-map-SUMMARY.md`

**Phase 3 plans:**

- `.planning/phases/03-slack-notion-agent-team-integration-context/01-agent-team-project-card-PLAN.md`
- `.planning/phases/03-slack-notion-agent-team-integration-context/02-config-and-sync-artifacts-PLAN.md`
- `.planning/phases/03-slack-notion-agent-team-integration-context/03-integration-safety-contracts-PLAN.md`

**Phase 3 execution summaries:**

- `.planning/phases/03-slack-notion-agent-team-integration-context/01-agent-team-project-card-SUMMARY.md`
- `.planning/phases/03-slack-notion-agent-team-integration-context/02-config-and-sync-artifacts-SUMMARY.md`
- `.planning/phases/03-slack-notion-agent-team-integration-context/03-integration-safety-contracts-SUMMARY.md`

**Operating workflow docs:**

- `.planning/WORKFLOW-CONVENTIONS.md`
- `.planning/UPDATE-RULES.md`
- `.planning/GSD-HANDOFF.md`

Update rules live in `.planning/UPDATE-RULES.md`.

## Kickoff Assets

| Artifact | Purpose |
|----------|---------|
| `.planning/KICKOFF.md` | Mission, best-in-class bar, operating loop |
| `.planning/AGENT-OPERATING-MODEL.md` | Agent roles, handoffs, quality gates, scaling model |
| `.planning/QUALITY-GATES.md` | Completion standard for future work |
| `.planning/SCALE-REFINEMENT-BACKLOG.md` | Prioritized refinement backlog |
| `.planning/WORKSPACE-MAP.md` | Brownfield map of the KnowledgeGraph workspace |
| `.planning/TOOL-INDEX.md` | Active and candidate tool inventory |
| `.planning/DATA-REGISTRY.md` | Data classification and source-of-truth registry |
| `.planning/INTEGRATION-CONTRACTS.md` | Slack, Notion, GitHub, PropertyPeek contracts |
| `.planning/OPERATING-RUNBOOK.md` | Maintenance workflow |
| `.planning/DECISIONS.md` | Decision log and open decisions |

## Core Value

Make local project knowledge easy to find, trust, update, and turn into executable work.

## Known Important Paths

| Purpose | Path |
|---------|------|
| KnowledgeGraph root | `C:\Users\j_car\KnowledgeGraph` |
| GSD local runtime | `C:\Users\j_car\KnowledgeGraph\.codex` |
| GSD planning docs | `C:\Users\j_car\KnowledgeGraph\.planning` |
| Slack/Notion agent-team project | `C:\Users\j_car\KnowledgeGraph\tools\slack-agent-team` |
| Agent-team runtime data | `C:\Users\j_car\KnowledgeGraph\tools\slack-agent-team\data` |
| Agent-team SQLite database | `C:\Users\j_car\KnowledgeGraph\tools\slack-agent-team\data\agent_team.db` |
| Agent-team config | `C:\Users\j_car\KnowledgeGraph\tools\slack-agent-team\.env` |
| PII Redactor product tool | `C:\Users\j_car\KnowledgeGraph\tools\pii-redactor` |
| PII Redactor KG/RAG firewall docs | `C:\Users\j_car\KnowledgeGraph\tools\pii-redactor\docs\KG_RAG_FIREWALL.md` |
| Secure source registration wrapper | `C:\Users\j_car\KnowledgeGraph\scripts\register-source-secure.ps1` |
| PropertyPeek agile source | `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile` |

## Decisions Made

- Installed GSD locally rather than globally.
- Initialized planning docs manually because the current Codex session cannot auto-load newly installed local skills.
- Used parallel discovery agents to shape the workspace map, agent operating model, and Slack/Notion integration contracts.
- Promoted `tools/slack-agent-team` to a first-class indexed tool in `.planning/TOOL-INDEX.md`.
- Documented Notion, Slack, GitHub, and PropertyPeek contracts without secret values.
- Did not expose Notion or Slack auth values.
- Did not run git operations.
- Positioned PII Redactor as the mandatory pre-ingestion firewall for KnowledgeGraph and RAG workflows.
- Preserved raw-to-redacted provenance requirements through manifest metadata rather than allowing raw PII into graph/vector stores.
- Kept post-productization validation as a separate explicit step to avoid silently claiming production status after unvalidated edits.

## Next Actions

1. On the GPU machine, pull from `\\192.168.100.2\KnowledgeGraphMig`.
2. Restore on GPU machine and run `migration\restore-on-gpu-machine.ps1`.
3. Run GPU production gate with Ollama/Qwen.
4. Close source share with `migration\ethernet-close-share.ps1`.
5. Add a non-disposable pilot batch through `scripts\register-source-secure.ps1`.
6. Package a release branch or archive once pilot evidence is accepted.
4. Add larger real-document pilot batches before broad unattended ingestion.
5. Update production readiness from controlled pilot to broader release only after live pilot evidence is collected.

## Open Questions

- Should KnowledgeGraph be treated primarily as a personal knowledge base, a project control plane, or both?
- Should Slack/Notion agent-team become the main operational interface for KnowledgeGraph?
- Which directories are canonical sources of truth versus generated or archived material?

---
*State initialized: 2026-04-30 after applying GSD to KnowledgeGraph*
