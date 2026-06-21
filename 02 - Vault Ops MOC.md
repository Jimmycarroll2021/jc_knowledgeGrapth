---
type: system
status: active
source_ids:
  - SRC-001
  - SRC-013
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases:
  - Vault Ops
  - Ops MOC
tags:
  - system
---
# Vault Operations Map

The operator-facing map for source intake, compilation, and validation.

---

## Start Here

- [[Operations]] â€” quick dashboard
- [[KnowledgeForge â€” Map of Content]] â€” content index
- [[Ingest Playbook]] â€” end-to-end workflow

---

## Source Layer

- `papers/` â€” source papers and converted text
- `raw/inbox/` â€” unprocessed intake
- `raw/web/` â€” clipped web sources
- `raw/assets/` â€” attachments and images
- `manifests/sources.csv` â€” canonical source registry

---

## System Notes

- [[Note Schema]]
- [[Ingest Playbook]]
- [[Ingest Log]]

---

## Scripts

- `scripts/register-source.ps1`
- `scripts/compile-source.ps1`
- `scripts/lint-wiki.ps1`
- `scripts/stale-report.ps1`

---

## Working Loop

1. Register a source.
2. Generate candidate notes.
3. Update the compiled wiki.
4. Log the ingest.
5. Run lint and stale checks.
