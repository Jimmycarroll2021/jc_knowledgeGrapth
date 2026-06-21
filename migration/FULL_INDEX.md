# Full Migration Index

This is the human-readable index for the KnowledgeGraph migration package.

For the exact file-by-file inventory, use:

```text
migration\LOCAL-MIGRATION-INVENTORY.json
```

## Workspace Root

```text
C:\Users\j_car\KnowledgeGraph
```

## Migration Package

| Path | Purpose |
|---|---|
| `migration\README.md` | Start here. Copy/restore commands. |
| `migration\MIGRATION_PLAN.md` | Full migration plan and validation steps. |
| `migration\FULL_INDEX.md` | This human-readable index. |
| `migration\GPU_MACHINE_CHECKLIST.md` | Checklist for the GPU machine. |
| `migration\export-knowledgegraph.ps1` | Copies full project to USB destination. |
| `migration\inventory.ps1` | Generates file inventory, optionally with SHA256 hashes. |
| `migration\restore-on-gpu-machine.ps1` | Checks Python, Docker, Ollama, and model availability after restore. |
| `migration\ethernet-source-open-share.ps1` | Opens read-only SMB share for direct Ethernet transfer. |
| `migration\ethernet-target-pull.ps1` | Pulls project from source machine over direct Ethernet using robocopy. |
| `migration\ethernet-close-share.ps1` | Removes the temporary SMB share. |
| `migration\ethernet-static-ip-notes.md` | Static IP setup notes for direct cable transfer. |
| `migration\LOCAL-MIGRATION-INVENTORY.json` | Baseline machine-readable local inventory. |

## Project Planning and GSD

| Path | Purpose |
|---|---|
| `.planning\STATE.md` | Current project state and next actions. |
| `.planning\PROJECT.md` | Project definition. |
| `.planning\ROADMAP.md` | Roadmap and phases. |
| `.planning\phases` | Phase plans and execution summaries. |
| `.codex` | Local Codex/GSD runtime config. |

## KnowledgeGraph Vault

| Path | Purpose |
|---|---|
| `00 - MOC.md` | Main map of content. |
| `01 - Operations.md` | Operations notes. |
| `02 - Vault Ops MOC.md` | Vault operations map. |
| `algorithms` | Algorithm notes. |
| `books` | Book notes. |
| `concepts` | Concept notes. |
| `knowledgeforge` | KnowledgeForge architecture and KG design docs. |
| `paper-notes` | Paper notes. |
| `papers` | Paper/source documents. |
| `people` | People notes. |

## Manifests and Data Registries

| Path | Purpose |
|---|---|
| `manifests\sources.csv` | Registered KnowledgeGraph source registry. |
| `manifests\pii-redaction` | PII redaction manifests produced by secure ingestion. |
| `raw` | Raw and redacted source files. |
| `raw\redacted` | Redacted-only sources safe for KG/RAG ingestion. |
| `scripts\register-source.ps1` | Direct source registration, now redacted-only by default unless `-AllowRaw`. |
| `scripts\register-source-secure.ps1` | Secure source registration through PII Redactor. |

## PII Redactor Product

Root:

```text
tools\pii-redactor
```

| Path | Purpose |
|---|---|
| `tools\pii-redactor\pii_redactor` | Core Python library: config, detector, validators, pipeline, CLI. |
| `tools\pii-redactor\api` | FastAPI service. |
| `tools\pii-redactor\docker` | Dockerfile and deployment assets. |
| `tools\pii-redactor\pyproject.toml` | Python package config and CLI entry point. |
| `tools\pii-redactor\requirements-api.txt` | Minimal API/container requirements. |
| `tools\pii-redactor\README.md` | Product README. |

## PII Redactor Docs

| Path | Purpose |
|---|---|
| `tools\pii-redactor\docs\KG_RAG_FIREWALL.md` | KG/RAG firewall architecture. |
| `tools\pii-redactor\docs\KG_RAG_PRODUCTIZATION_VALIDATION_20260504.md` | Latest productization validation evidence. |
| `tools\pii-redactor\docs\OLLAMA_DOCKER_DEPLOYMENT.md` | Docker + Ollama/Qwen deployment guide. |
| `tools\pii-redactor\docs\PRODUCTION_OPERATOR_CHECKLIST.md` | Operator checklist for keys, audit, re-identification, KG/RAG controls. |
| `tools\pii-redactor\docs\PRODUCTION_READINESS_REPORT.md` | Readiness report. |
| `tools\pii-redactor\docs\PRODUCTION_HARDENING.md` | Production hardening notes. |

## PII Test Corpora and Evidence

| Path | Purpose |
|---|---|
| `tools\pii-redactor\scale-tests\fixtures` | Converted benchmark fixtures in `documents.jsonl` / `expected_labels.jsonl` format. |
| `tools\pii-redactor\scale-tests\fixtures\registry-autonomous.json` | Main production gate registry. |
| `tools\pii-redactor\scale-tests\fixtures\registry-kaggle-complete.json` | New Kaggle-complete registry, 522,001 docs. |
| `tools\pii-redactor\scale-tests\external` | Original external downloads, including Kaggle archives. |
| `tools\pii-redactor\scale-tests\external\kaggle-complete` | Downloaded Kaggle datasets and conversion results. |
| `tools\pii-redactor\scale-tests\runs` | Benchmark and production-gate run outputs. |
| `tools\pii-redactor\scale-tests\reports` | Human reports. |

Latest passing full gate:

```text
tools\pii-redactor\scale-tests\runs\20260504-production-gate-kg-rag-productization-4
```

Important Kaggle-complete assets:

```text
tools\pii-redactor\scale-tests\prepare_kaggle_complete_fixtures.py
tools\pii-redactor\scale-tests\fixtures\registry-kaggle-complete.json
tools\pii-redactor\scale-tests\external\kaggle-complete\conversion-results.json
```

Note: the official Kaggle PII competition archive returned `403 Forbidden`; the Kaggle account likely needs competition rule acceptance before download.

## Databases

Important known DB:

```text
tools\slack-agent-team\data\agent_team.db
```

Additional SQLite test-run DBs exist under:

```text
tools\slack-agent-team\data\test-runs
```

The inventory JSON contains the full DB list.

## Secrets and Sensitive Files

The migration may include:

- PII test data.
- Raw and redacted documents.
- Redaction audit artifacts.
- `.env` files under tools.
- Local certificate/key files under `system\remote-desktop`.
- SQLite databases.

Do not put this package on an untrusted USB stick or cloud folder.

## GPU Machine First Commands

```powershell
Set-Location <target-drive>\KnowledgeGraph
.\migration\restore-on-gpu-machine.ps1 -PullModel
```

Then:

```powershell
Set-Location <target-drive>\KnowledgeGraph\tools\pii-redactor
python -m compileall -q pii_redactor api scale-tests
python scale-tests\run_production_gate.py --registry scale-tests\fixtures\registry-autonomous.json --include-ollama --ollama-model qwen2.5:7b --out scale-tests\runs\gpu-restore-production-gate
```

## USB Export Command

Replace `E:\` with the USB drive letter:

```powershell
Set-Location C:\Users\j_car\KnowledgeGraph
.\migration\export-knowledgegraph.ps1 -DestinationRoot E:\KG-MIGRATION-20260504 -Mode Full
.\migration\inventory.ps1 -Root E:\KG-MIGRATION-20260504\KnowledgeGraph -Out E:\KG-MIGRATION-20260504\MIGRATION-INVENTORY.json
```
