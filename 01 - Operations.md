---
type: system
status: active
source_ids:
  - SRC-001
  - SRC-013
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - system
---
# Operations

Operator dashboard for the vault.

## Entry Points

- [[00 - MOC]] â€” browse the subject matter
- [[Vault Operations Map]] â€” browse the operating layer
- `manifests/sources.csv` â€” inspect registered sources directly

---

## Core Notes

- [[00 - MOC]]
- [[Knowledge Graph]]
- [[Graph Neural Network]]
- [[KF - Architecture Overview]]

## Workflow

- [[Ingest Log]]
- [[Note Schema]]
- [[Ingest Playbook]]
- [[Vault Operations Map]]

## Source Registry

- `manifests/sources.csv`
- `papers/`
- `raw/inbox/`
- `raw/web/`
- `raw/assets/`

## Validation

- `powershell -ExecutionPolicy Bypass -File .\scripts\lint-wiki.ps1`
- `powershell -ExecutionPolicy Bypass -File .\scripts\stale-report.ps1`
- `powershell -ExecutionPolicy Bypass -File .\scripts\compile-source.ps1 -SourceId <id>`

---

## What Changed

- Compiled notes now carry frontmatter for provenance and review dates.
- Sources are tracked in `manifests/sources.csv`.
- Intake and maintenance flow is documented under `system/`.
