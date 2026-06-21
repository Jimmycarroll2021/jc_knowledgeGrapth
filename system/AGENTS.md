# KnowledgeGraph Maintainer Contract

This vault follows a Karpathy-style compile-first workflow.

Core rules:
- Treat `papers/` and `raw/` as source layers. Read them, but do not silently rewrite them.
- Treat `concepts/`, `algorithms/`, `people/`, `paper-notes/`, `books/`, `knowledgeforge/`, `00 - MOC.md`, and `01 - Operations.md` as the compiled wiki.
- Every ingest must write back to `manifests/sources.csv`, `logs/ingest-log.md`, and the touched compiled notes.
- Prefer updating a small set of relevant notes over creating duplicate pages.
- Preserve narrative note quality. Do not collapse pages into terse database records.
- Keep frontmatter compliant with [system/note-schema.md](system/note-schema.md).

Standard workflow:
1. Register a new source with `scripts/register-source.ps1`.
2. Review candidate pages with `scripts/compile-source.ps1`.
3. Update the compiled notes and paper note(s).
4. Append an entry to `logs/ingest-log.md`.
5. Run `scripts/lint-wiki.ps1` and `scripts/stale-report.ps1`.

Defaults:
- Human review is required before multi-note writeback.
- `source_ids` should point to canonical rows in `manifests/sources.csv`.
- `status` should be one of `seeded`, `active`, `draft`, or `archived`.
