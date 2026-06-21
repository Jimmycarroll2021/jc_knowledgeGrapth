# KnowledgeGraph Migration Package

This folder prepares the full `KnowledgeGraph` workspace for transfer to a GPU machine.

Source workspace:

```text
C:\Users\j_car\KnowledgeGraph
```

Current inventory:

```text
migration\LOCAL-MIGRATION-INVENTORY.json
```

Inventory baseline:

- Files: 3,905
- Bytes: 6,208,857,606
- Approx size: 6.21 GB

## What This Package Contains

This migration includes the complete KnowledgeGraph workspace:

- KnowledgeGraph vault files.
- GSD planning state under `.planning`.
- PII Redactor source, API, CLI, tests, fixtures, Kaggle corpora, runs, docs, and Docker files.
- Raw and redacted source data.
- PII redaction manifests and source registry.
- Slack/agent-team databases and runtime data under `tools`.
- Migration scripts and GPU restore checklist.

Treat the USB stick as sensitive. It includes PII test corpora, audit artifacts, local databases, raw/redacted data, cert/key files, and local configuration files.

## Copy to USB

Replace `E:\` with your USB drive letter:

```powershell
Set-Location C:\Users\j_car\KnowledgeGraph
.\migration\export-knowledgegraph.ps1 -DestinationRoot E:\KG-MIGRATION-20260504 -Mode Full
.\migration\inventory.ps1 -Root E:\KG-MIGRATION-20260504\KnowledgeGraph -Out E:\KG-MIGRATION-20260504\MIGRATION-INVENTORY.json
```

## Transfer Directly Over Ethernet

This source machine currently has Ethernet available at:

```text
192.168.100.2
```

On this source machine, run PowerShell as Administrator:

```powershell
Set-Location C:\Users\j_car\KnowledgeGraph
.\migration\ethernet-source-open-share.ps1
```

On the GPU machine, run:

```powershell
.\migration\ethernet-target-pull.ps1 -SourceIp 192.168.100.2 -DestinationRoot C:\KnowledgeGraph
```

When finished on this source machine:

```powershell
.\migration\ethernet-close-share.ps1
```

Optional slower hash inventory:

```powershell
.\migration\inventory.ps1 -Root E:\KG-MIGRATION-20260504\KnowledgeGraph -Out E:\KG-MIGRATION-20260504\MIGRATION-INVENTORY-HASHED.json -WithHashes
```

## Restore on GPU Machine

Copy the `KnowledgeGraph` folder from the USB stick to the GPU machine.

Then run:

```powershell
Set-Location <target-drive>\KnowledgeGraph
.\migration\restore-on-gpu-machine.ps1 -PullModel
```

The default model is:

```text
qwen2.5:7b
```

## Validate on GPU Machine

```powershell
Set-Location <target-drive>\KnowledgeGraph\tools\pii-redactor
python -m compileall -q pii_redactor api scale-tests
python scale-tests\run_production_gate.py --registry scale-tests\fixtures\registry-autonomous.json --include-ollama --ollama-model qwen2.5:7b --out scale-tests\runs\gpu-restore-production-gate
```

## Key Files

- `migration\MIGRATION_PLAN.md`
- `migration\FULL_INDEX.md`
- `migration\GPU_MACHINE_CHECKLIST.md`
- `migration\export-knowledgegraph.ps1`
- `migration\inventory.ps1`
- `migration\restore-on-gpu-machine.ps1`
- `tools\pii-redactor\docs\OLLAMA_DOCKER_DEPLOYMENT.md`
- `tools\pii-redactor\docs\PRODUCTION_OPERATOR_CHECKLIST.md`
- `tools\pii-redactor\docs\KG_RAG_PRODUCTIZATION_VALIDATION_20260504.md`

## Latest Known Good State

Latest passing PII production gate:

```text
tools\pii-redactor\scale-tests\runs\20260504-production-gate-kg-rag-productization-4
```

Latest secure KnowledgeGraph wrapper smoke:

```text
manifests\pii-redaction\20260504-092142.jsonl
```

Registered redacted smoke source:

```text
SRC-015 -> raw/redacted/disposable-secure-pii-smoke-20260504.txt
```
