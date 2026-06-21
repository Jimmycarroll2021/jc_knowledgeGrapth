# KnowledgeGraph + PII Redactor Migration Plan

Purpose: move the full KnowledgeGraph workspace, including the PII Redactor product, datasets, manifests, databases, planning state, validation evidence, and operational scripts, to a GPU machine.

Source root:

```text
C:\Users\j_car\KnowledgeGraph
```

Target root on GPU machine:

```text
<target-drive>\KnowledgeGraph
```

## Migration Policy

This is a full-fidelity migration. It preserves:

- KnowledgeGraph vault content.
- `.planning` GSD state.
- PII Redactor source code.
- PII fixtures, Kaggle downloads, converted corpora, run evidence, and reports.
- `manifests`, including PII redaction manifests and source registry.
- `raw`, including redacted outputs and any staged raw sources.
- SQLite databases under tools, including Slack/agent-team data and test-run DBs.
- Deployment docs and scripts.
- Local config files present under the project tree.

Important: this workspace contains PII test data, redaction audit artifacts, local cert/key files, and possibly service configuration. Treat the USB stick as sensitive.

## Export Steps on Current Machine

1. Insert the USB stick.
2. Identify the USB drive letter, for example `E:\`.
3. Run:

```powershell
Set-Location C:\Users\j_car\KnowledgeGraph
.\migration\export-knowledgegraph.ps1 -DestinationRoot E:\KG-MIGRATION-20260504 -Mode Full
```

4. Generate inventory:

```powershell
.\migration\inventory.ps1 -Root E:\KG-MIGRATION-20260504\KnowledgeGraph -Out E:\KG-MIGRATION-20260504\MIGRATION-INVENTORY.json
```

5. Optional slower integrity inventory with hashes:

```powershell
.\migration\inventory.ps1 -Root E:\KG-MIGRATION-20260504\KnowledgeGraph -Out E:\KG-MIGRATION-20260504\MIGRATION-INVENTORY-HASHED.json -WithHashes
```

## Restore Steps on GPU Machine

1. Copy `KnowledgeGraph` from the USB stick to the final location.
2. Open PowerShell at the restored root.
3. Run:

```powershell
Set-Location <target-drive>\KnowledgeGraph
.\migration\restore-on-gpu-machine.ps1
```

4. Confirm prerequisites:

- Python 3.12 or compatible.
- Docker Desktop or Docker Engine.
- Ollama installed.
- `qwen2.5:7b` pulled, or a better GPU-fit model selected.
- Kaggle CLI only needed for future dataset pulls, not for already-downloaded fixtures.

## Post-Restore Validation

From:

```powershell
Set-Location <target-drive>\KnowledgeGraph\tools\pii-redactor
```

Run fast checks:

```powershell
python -m compileall -q pii_redactor api scale-tests
python -m pii_redactor.cli gate --input ..\..\raw\redacted\disposable-secure-pii-smoke-20260504.txt --output scale-tests\runs\gpu-restore-gate-smoke.json
```

Run full gate when ready:

```powershell
python scale-tests\run_production_gate.py --registry scale-tests\fixtures\registry-autonomous.json --include-ollama --ollama-model qwen2.5:7b --out scale-tests\runs\gpu-restore-production-gate
```

Run Kaggle-complete deterministic gate when you want the larger corpus:

```powershell
python scale-tests\run_pii_eval_suite.py --profile full --backend mock --registry scale-tests\fixtures\registry-kaggle-complete.json --out scale-tests\runs\gpu-restore-kaggle-complete-deterministic
```

## Product Entry Points

PII Redactor:

```text
tools\pii-redactor
```

KG secure ingestion wrapper:

```text
scripts\register-source-secure.ps1
```

Deployment docs:

```text
tools\pii-redactor\docs\OLLAMA_DOCKER_DEPLOYMENT.md
tools\pii-redactor\docs\PRODUCTION_OPERATOR_CHECKLIST.md
tools\pii-redactor\docs\KG_RAG_PRODUCTIZATION_VALIDATION_20260504.md
```

Latest known passing full gate:

```text
tools\pii-redactor\scale-tests\runs\20260504-production-gate-kg-rag-productization-4
```

## Known Caveats

- The official Kaggle PII competition download returned `403 Forbidden` on this machine. That usually means the Kaggle account must accept the competition rules in the browser before download.
- The downloaded Kaggle datasets and converted fixtures are already present under `tools\pii-redactor\scale-tests`.
- Do not assume production broad rollout just because restore succeeds. Run a GPU-machine gate after migration.
