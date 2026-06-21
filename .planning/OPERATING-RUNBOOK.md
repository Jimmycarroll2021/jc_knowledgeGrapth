# Operating Runbook

**Project:** KnowledgeGraph

## Daily Start

1. Open `C:\Users\j_car\KnowledgeGraph`.
2. Read `.planning/STATE.md`.
3. Check the current phase in `.planning/ROADMAP.md`.
4. Pick the next item from `.planning/SCALE-REFINEMENT-BACKLOG.md`.
5. Update state when meaningful work is complete.

Detailed conventions live in `.planning/WORKFLOW-CONVENTIONS.md`.

## Adding New Source Material

1. Put raw material in the appropriate source/intake area.
2. Register provenance in the relevant manifest.
3. Compile derived knowledge into the correct wiki/notes area.
4. Link compiled notes back to sources.
5. Update `DATA-REGISTRY.md` if a new data class or canonical source appears.

## Adding a New Tool

1. Place the tool under `tools` only if it is an active operational project.
2. Add an entry to `TOOL-INDEX.md`.
3. Document entrypoint, config path, data path, logs/output path, and health check.
4. Document env var names only.
5. Add integration contracts if it talks to external systems.

## Updating Slack/Notion Agent Team

1. Start from `TOOL-INDEX.md` and `INTEGRATION-CONTRACTS.md`.
2. Keep local SQLite state and generated docs clearly separated from source data.
3. Use dry-run mode for Notion/GitHub/PropertyPeek writeback unless live writes are explicitly intended.
4. Standardize stable external IDs before adding new mirror behavior.
5. Update contracts when env keys, endpoints, or schemas change.

## Handling Secrets

- Never print token values.
- Never copy `.env` values into planning docs.
- Use env var names only.
- If a secret is accidentally exposed, stop and rotate it before continuing.

## Handling Temp or Unknown Artifacts

1. Classify the artifact in `DATA-REGISTRY.md`.
2. Decide whether it is source, generated, runtime, config, temp, or external.
3. Do not delete or move it without explicit approval.
4. If it is operational residue, add a cleanup backlog item.

## Closing Meaningful Work

Before calling work done:

1. Check the quality gates.
2. Update the relevant planning artifact.
3. Add or update a decision if behavior changed.
4. Update `.planning/STATE.md`.
5. Capture follow-up work in the backlog.

## Phase Closure Checklist

- Current phase has at least one `*-PLAN.md` file under `.planning/phases/`.
- Requirements covered by the phase are listed in each plan frontmatter.
- `.planning/STATE.md` names the current phase and next command.
- No secret values were added to planning docs.
- Follow-up work is captured in `.planning/SCALE-REFINEMENT-BACKLOG.md`.

---
*Updated during Phase 1 execution.*
