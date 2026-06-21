# Note Schema

Compiled notes in this vault should use YAML frontmatter with this shape:

```yaml
---
type: concept
status: active
source_ids:
  - SRC-001
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
```

Required fields:
- `type`: `concept`, `algorithm`, `person`, `paper-note`, `book`, `knowledgeforge`, `moc`, `system`
- `status`: `seeded`, `active`, `draft`, `archived`
- `source_ids`: list of source IDs from `manifests/sources.csv`
- `last_compiled`: ISO date of last synthesis update
- `last_reviewed`: ISO date of human review
- `aliases`: Obsidian aliases list
- `tags`: list of vault tags without `#`

Rules:
- Keep the existing markdown body prose-first.
- Preserve the top-level `# Title` heading under the frontmatter.
- `paper-notes/` pages should point to a single canonical source when possible.
- `moc` and `system` notes may use broad provenance when they synthesize multiple sources.
