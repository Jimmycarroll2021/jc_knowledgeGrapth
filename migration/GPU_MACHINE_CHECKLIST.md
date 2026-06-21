# GPU Machine Migration Checklist

## Before Copy

- Use `migration\export-knowledgegraph.ps1` to copy to the USB stick.
- Generate `MIGRATION-INVENTORY.json`.
- Treat the USB stick as sensitive because it contains PII fixtures, audit artifacts, local configs, and databases.

## After Copy

- Put the folder at `<target-drive>\KnowledgeGraph`.
- Run `migration\restore-on-gpu-machine.ps1`.
- Confirm Python, Docker, and Ollama are available.
- Pull or confirm the model: `qwen2.5:7b`.

## PII Redactor GPU Validation

```powershell
Set-Location <target-drive>\KnowledgeGraph\tools\pii-redactor
python -m compileall -q pii_redactor api scale-tests
python scale-tests\run_production_gate.py --registry scale-tests\fixtures\registry-autonomous.json --include-ollama --ollama-model qwen2.5:7b --out scale-tests\runs\gpu-restore-production-gate
```

## Docker Validation

```powershell
docker build -f docker\Dockerfile -t pii-redactor-api:gpu .
```

Then follow:

```text
tools\pii-redactor\docs\OLLAMA_DOCKER_DEPLOYMENT.md
```

## Secure KnowledgeGraph Ingestion

Use:

```powershell
.\scripts\register-source-secure.ps1 -Path <source> -Title <title> -SourceType other -Policy kg_rag_default
```

Do not use direct raw source registration unless a source is explicitly reviewed as non-PII and you pass `-AllowRaw`.

## Verify Critical Assets Exist

- `.planning\STATE.md`
- `manifests\sources.csv`
- `manifests\pii-redaction`
- `raw\redacted`
- `scripts\register-source-secure.ps1`
- `tools\pii-redactor\pii_redactor`
- `tools\pii-redactor\api`
- `tools\pii-redactor\scale-tests\fixtures\registry-autonomous.json`
- `tools\pii-redactor\scale-tests\fixtures\registry-kaggle-complete.json`
- `tools\pii-redactor\scale-tests\external\kaggle-complete`
- `tools\pii-redactor\docs\KG_RAG_PRODUCTIZATION_VALIDATION_20260504.md`
- `tools\slack-agent-team\data\agent_team.db`
