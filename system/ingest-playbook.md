# Ingest Playbook

This vault uses batch compile helpers, but not autonomous overwrite.

## Intake

1. Drop a new source into `raw/inbox/`, `raw/web/`, or `papers/`.
2. Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\register-source.ps1 -Path <path-to-source> -SourceType <paper|book|article|note>
```

3. Review the assigned `source_id` in `manifests/sources.csv`.

## Compile

1. Generate candidate notes:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\compile-source.ps1 -SourceId SRC-014
```

2. Read the source and decide which compiled pages should change.
3. Update:
- the source-specific note if one exists
- the relevant concept, algorithm, person, or KnowledgeForge notes
- `00 - MOC.md` or `01 - Operations.md` if navigation changed

## Writeback

Append a log entry to `logs/ingest-log.md` with:
- `source_id`
- source title
- notes touched
- contradictions, merges, or follow-up work

## Validation

Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\lint-wiki.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\stale-report.ps1
```

## Decision rules

- Prefer editing an existing page over creating a synonym page.
- If a new concept is needed, link it from at least one existing note and `00 - MOC.md`.
- If a source changes the vault’s synthesis, revise the older page instead of only appending a new summary.
