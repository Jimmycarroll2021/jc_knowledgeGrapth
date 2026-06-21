# Quality Gates

**Project:** KnowledgeGraph

These gates define the minimum bar for work to be considered complete.

## Gate 1: Discoverability

A future agent or human must be able to answer:

- Where is the artifact?
- What owns it?
- Is it canonical, generated, runtime, archived, or temporary?
- What should update it?

## Gate 2: Safety

Work must not:

- Secret values must not appear in planning docs or chat.
- Raw PII must not appear in planning docs, generated docs, Notion pages, or GitHub issues unless explicitly approved.
- Print token values.
- Copy `.env` secret values into planning docs.
- Move or delete existing data without explicit approval.
- Treat test output as production state.
- Run destructive git or filesystem commands without explicit approval.

## Gate 3: Traceability

Each meaningful change should connect to at least one of:

- A roadmap phase.
- A requirement ID.
- A decision record.
- A state update.
- A named refinement backlog item.

## Gate 4: Integration Contract

For Slack, Notion, GitHub, and PropertyPeek integrations, document:

- Entry point.
- Required env vars by key name only.
- Local data written.
- External data read or written.
- Failure mode.
- Safe test path.

## Gate 5: Operational Fitness

Before a tool is treated as operational, it needs:

- Start command or entrypoint.
- Config location.
- Data location.
- Log or transcript location.
- Known limitations.
- Recovery procedure.

## Gate 6: Scale Readiness

Before adding automation, confirm:

- Source-of-truth path is documented.
- Generated output path is documented.
- Ownership is clear.
- The operation is idempotent or has a rollback path.
- There is a dry-run path for writes to external systems.

## Gate 7: Runtime Data Protection

Before touching runtime state:

- Runtime databases must be backed up before migration or cleanup.
- SQLite files, sync manifests, reports, and generated transcripts must be classified before edits.
- External Notion/GitHub writes should default to dry-run unless live write intent is explicit.
- Moving or deleting existing data requires explicit approval.
- Root git/versioning remains an open decision, not an assumed action.

## Gate 8: PII Protection

Before persisting, mirroring, or generating artifacts from user-supplied text:

- Detect obvious PII patterns, including email addresses, phone numbers, tax identifiers, social security numbers, and payment card numbers.
- Redact detected PII before storing request text when possible.
- Route PII-bearing requests to Governance.
- Require human approval before creating backlog cards, Notion pages, GitHub issues, or docs from PII-bearing content.
- Follow `.planning/PII-POLICY.md`.

---
*Updated after PII handling fix.*
