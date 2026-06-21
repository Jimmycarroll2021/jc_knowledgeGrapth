# Workflow Conventions

**Project:** KnowledgeGraph

## New Source Material

- Add raw inputs to `raw`, `papers`, `books`, or another source/reference area.
- Preserve provenance.
- Register source changes in manifests when applicable.
- Do not rewrite source material as compiled notes.

## Compiled Notes

- Put derived knowledge in `concepts`, `paper-notes`, `algorithms`, `people`, or the appropriate compiled area.
- Link compiled notes back to sources.
- Update relevant MOCs when a new durable topic appears.

## New Tool Intake

- Put active tools under `tools`.
- Add or update `.planning/TOOL-INDEX.md`.
- Document entrypoint, config, data, outputs, health check, risks, and secret policy.
- Add integration contracts if external systems are involved.

## Runtime Data

- Classify runtime data in `.planning/DATA-CATALOG.md`.
- Back up runtime databases before migration or cleanup.
- Never treat runtime databases as planning source.

## Generated Outputs

- Store generated docs, reports, transcripts, and sync reports in documented output paths.
- Record the source process that created them.
- Do not treat generated output as canonical unless explicitly promoted.

## Manifests and Logs

- Treat manifests as provenance/control data.
- Treat logs as append-only unless a cleanup plan is approved.

## External References

- Put linked-system paths in `.planning/EXTERNAL-REFERENCES.md`.
- Document source-of-truth boundaries before syncing or writing externally.

## Temp and Unclassified Artifacts

- Mark unknown areas as `Temp` or `Unclassified`.
- Requires explicit approval before cleanup.

---
*Created during Phase 4 execution.*
