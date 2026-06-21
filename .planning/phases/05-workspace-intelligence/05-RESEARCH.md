# Phase 5: Workspace Intelligence — Research

**Researched:** 2026-04-30
**Domain:** Knowledge base indexing, static markdown documentation, workspace auditing
**Confidence:** HIGH

## Summary

Phase 5 is a documentation and auditing phase — no runtime dependencies, no new libraries, no complex tech stack. The work is: scan the workspace, write a durable content index, document naming conventions, identify stale artifacts, and update WORKFLOW-CONVENTIONS.md with transcript placement rules.

The KnowledgeGraph is a well-structured knowledge vault with ~90 content files across 9 knowledge categories (algorithms, concepts, paper-notes, papers, people, books, knowledgeforge, scripts, manifests). All 13 registered sources in `manifests/sources.csv` are compiled. The category structure is clean and consistent.

The main gap is the absence of a single navigable index. A future agent currently must scan 9+ directories to orient itself. `CONTENT-INDEX.md` closes that gap. Secondary work is identifying and classifying stale artifacts (tmp files, VNC tools, a paper stub) that clutter the root.

**Primary recommendation:** Write `.planning/CONTENT-INDEX.md` as the top-level index, update `WORKFLOW-CONVENTIONS.md` with transcript placement, and produce a stale-artifact report section. No tooling, no scripts, no installs required for this phase.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

**Scope:** Phase 5 covers P2 Workspace Intelligence items (KG-201 to KG-205). P1 Slack/Notion deepening and P3 Automation scripts are deferred.

**In scope:**
- Content index of notes, papers, manifests, scripts, and tools
- Freshness metadata on important indexes
- Stale/duplicate/orphaned artifact identification
- Naming conventions for new project areas (document existing pattern)
- Definition of where agent transcripts and task outputs should live

**Out of scope:**
- Health-check scripts (P3)
- Notion/Slack mirroring of index content (P3/P4)
- Moving or deleting existing content
- Secret exposure

**Index Mechanism:** Static markdown with freshness timestamps. Output: `.planning/CONTENT-INDEX.md`.

**Naming Conventions:** Preserve and document the existing top-level category directory convention. New project areas go under the most semantically appropriate existing category (max 2 levels deep without justification).

**Agent Transcript & Task Output Placement:**
- Workspace-level outputs → `logs/` at KG root
- Tool-local outputs → `tools/<tool-name>/logs/`
- Document in `.planning/WORKFLOW-CONVENTIONS.md`

**Git Strategy:** Opt-in git at KG root tracking `.planning/**`, tool source files (not data/, not .env), top-level manifests and scripts. This is a plan-step input — git initialization requires explicit review before running.

### Claude's Discretion

- Phase number 5 was inferred (next sequential after 1–4 roadmap).
- Scope was selected autonomously (P2 over P1/P3) based on dependency ordering.
- Git strategy decision was captured but flagged as plan-step input, not execution scope.

### Deferred Ideas (OUT OF SCOPE)

- MemPalace integration for semantic search over CONTENT-INDEX (P4)
- Notion mirror of CONTENT-INDEX for external visibility (P3/INT-01)
- Automated freshness refresh script (P3/KG-303)
- Slack query interface for KG content (P3/INT-02)
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| KG-201 | Generate a durable index of notes, papers, manifests, scripts, and tools | Full content inventory below — all categories scanned, item counts verified |
| KG-202 | Add freshness metadata for important indexes | Use file modification timestamps from `ls -la`; document pattern in CONTENT-INDEX.md |
| KG-203 | Identify stale, duplicate, or orphaned generated artifacts | Stale artifacts section below — 6+ items identified by type |
| KG-204 | Define naming conventions for new project areas | Naming conventions section reverse-engineered from existing content |
| KG-205 | Define where agent transcripts and task outputs should live | Two-tier placement already decided in CONTEXT.md; needs to land in WORKFLOW-CONVENTIONS.md |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Content indexing | `.planning/` docs | — | Matches existing doc-as-canon pattern |
| Freshness tracking | File modification dates (ls/stat) | CONTENT-INDEX timestamp field | No runtime needed; filesystem is authoritative |
| Stale artifact detection | Filesystem scan | Manual classification | No script needed for phase 5 scope |
| Naming conventions | `.planning/` doc | WORKFLOW-CONVENTIONS | Policy document, not enforcement |
| Transcript placement rule | WORKFLOW-CONVENTIONS.md | — | Existing doc already owns workflow rules |
| Git initialization | `.gitignore` + `git init` | — | Plan step, not execution scope per CONTEXT.md |

## Content Inventory (VERIFIED)

Full workspace scan completed 2026-04-30. [VERIFIED: direct filesystem scan]

### Knowledge Content

| Category | Files | Type | Notes |
|----------|-------|------|-------|
| `algorithms` | 6 .md | Compiled knowledge | GAT, GCN, GraphSAGE, Node2Vec, R-GCN, TransE |
| `concepts` | 22 .md | Compiled knowledge | Core KG/GNN concepts |
| `paper-notes` | 9 .md | Compiled knowledge | One per major paper |
| `papers` | 15 .md + 11 .pdf + 1 .docx | Source/reference | 13 in manifest (compiled), 1 stub (KG-Hub), 2 unregistered: `a-semantic-annotation-pipeline-tribology.md` and `references.md` |
| `people` | 5 .md | Compiled knowledge | Key researchers |
| `books` | 3 .md | Source/reference | 3 KG/GNN books |
| `knowledgeforge` | 8 .md | Design docs | KF architecture, component specs |
| `manifests` | 1 .csv | Provenance | sources.csv (13 entries, all compiled) |
| `logs` | 1 .md | Operational | ingest-log.md |
| `raw` | 3 dirs (empty) | Intake/inbox | inbox, web, assets — all empty (.gitkeep only) |

**Total knowledge content files:** ~90 .md files + 11 PDFs

### Control Plane

| Area | Files | Notes |
|------|-------|-------|
| `.planning` | 20 .md + 1 .json | Full GSD planning layer |
| Root entrypoints | 3 .md + 1 .md | `00 - MOC.md`, `01 - Operations.md`, `02 - Vault Ops MOC.md`, `AGENTS.md` |

### Scripts

| Script | Purpose | Category |
|--------|---------|---------|
| `compile-source.ps1` | Vault compilation workflow | Vault ops |
| `register-source.ps1` | Register new sources in manifest | Vault ops |
| `lint-wiki.ps1` | Lint vault notes | Vault ops |
| `normalize-frontmatter.ps1` | Frontmatter normalization | Vault ops |
| `stale-report.ps1` | Stale content reporting | Vault ops |
| `install-cloudflare-tunnel.ps1` | Cloudflare tunnel setup | System/infra |
| `install-remote-desktop.ps1` | Remote desktop setup | System/infra |
| `install-ultravnc-user-persistence.ps1` | UltraVNC persistence | System/infra |
| `start-ultravnc-detached.ps1` | Start UltraVNC | System/infra |
| `start-ultravnc-portable.ps1` | Start UltraVNC portable | System/infra |

**Note:** Scripts have two distinct categories — vault-ops scripts belong to the knowledge compilation workflow; infra scripts belong to remote-access setup. CONTENT-INDEX should reflect this split.

### Tools

| Tool | Status | Notes |
|------|--------|-------|
| `tools/slack-agent-team` | Active | Slack/Notion agent team — fully indexed in TOOL-INDEX.md |
| `tools/TightVNC` | Stale/unclassified | Remote desktop tool extract — see stale artifacts below |
| `tools/TightVNCExtract2` | Stale/unclassified | Duplicate extract |
| `tools/TightVNCExtract3` | Stale/unclassified | Duplicate extract |

## Stale Artifact Inventory [VERIFIED: filesystem scan]

These items are residue from prior operations. Per CONTEXT.md out-of-scope rules, **this phase identifies and classifies them — does not delete or move anything.**

| Artifact | Type | Classification | Risk | Recommended Action |
|----------|------|----------------|------|-------------------|
| `tmp-schtasks-query.txt` | Temp file (root) | Temp/empty | None (0 bytes) | Flag for manual cleanup |
| `tmp-schtasks-test.txt` | Temp file (root) | Temp/empty | None (0 bytes) | Flag for manual cleanup |
| `tmp-tightvnc/` | Temp dir (root) | Installer extract residue | Low | Flag for manual cleanup |
| `tmp-tightvnc.msi` | Installer (root) | Binary, 2.4MB | Low | Flag for manual cleanup |
| `tmp-ultravnc.zip` | Archive (root) | Binary, 5.1MB | Low | Flag for manual cleanup |
| `tools/TightVNC` | Tool dir | Duplicate/stale remote-desktop extract | Low | Explicit approval needed before cleanup |
| `tools/TightVNCExtract2` | Tool dir | Duplicate extract | Low | Explicit approval needed before cleanup |
| `tools/TightVNCExtract3` | Tool dir | Duplicate extract | Low | Explicit approval needed before cleanup |
| `papers/09_kghub_caufield_2023_STUB.md` | Stub paper ref | Incomplete — no .pdf, no compiled notes | Medium | Flag in index as stub/incomplete |
| `papers/a-semantic-annotation-pipeline-tribology.md` | Unregistered paper note | Not in manifests/sources.csv — content exists but no source ID | Low | Register in sources.csv or classify as orphaned |
| `papers/references.md` | Informal KnowledgeForge doc | Describes 10 foundational papers — not a manifest entry, not linked from MOC | Low | Register or move to knowledgeforge/ |
| `papers/a-semantic-annotation-pipeline-towards...tribology.docx` | Unregistered source .docx | Binary source doc — no manifest entry, no compiled note linking to it | Low | Register in sources.csv and convert/link |
| `system/generated-secrets/` | Secrets dir | Contains actual credentials | HIGH | Do NOT expose — flag path only, no action |

**Duplicate detection:** No duplicate .md files detected across categories. All 13 manifest entries map to unique files. No cross-directory name collisions found. 3 unregistered files found in `papers/` (tribology .md, references.md, tribology .docx) — not duplicates but untracked content. [VERIFIED: manual scan 2026-04-30]

## Naming Conventions [VERIFIED: reverse-engineered from existing content]

Existing naming patterns are consistent and should be preserved and documented:

### Knowledge Content

| Category | Pattern | Example |
|----------|---------|---------|
| `algorithms` | `ACRONYM.md` (caps) | `GCN.md`, `GAT.md` |
| `concepts` | `Title Case With Spaces.md` | `Graph Neural Network.md` |
| `paper-notes` | `Author YEAR - Short Title.md` | `Kipf 2016 - GCN.md` |
| `papers` | `NN_slug_author_year.md` (zero-padded numeric prefix) | `03_gcn_kipf_welling_2016.md` |
| `people` | `Firstname Lastname.md` | `Thomas Kipf.md` |
| `books` | `Full Title - Author(s).md` | `Building Knowledge Graphs - Barrasa & Webber.md` |
| `knowledgeforge` | `KF - Component Name.md` | `KF - Embedding Pipeline.md` |

### Scripts and Manifests

| Category | Pattern | Example |
|----------|---------|---------|
| `scripts` | `kebab-case-action.ps1` | `compile-source.ps1` |
| `manifests` | `noun.csv` or `noun.json` | `sources.csv` |
| `.planning` docs | `SCREAMING-KEBAB.md` | `WORKSPACE-MAP.md` |

### New Project Areas

For new knowledge categories with no existing match:
1. Use the most semantically close existing category.
2. If no fit: create new top-level directory, matching `lowercase-kebab` naming.
3. Register immediately in `WORKSPACE-MAP.md` and `CONTENT-INDEX.md`.
4. Do not nest more than 2 levels deep without explicit justification.

### Stub Convention

Papers without PDF or compiled notes: suffix `_STUB` before `.md`. Example: `09_kghub_caufield_2023_STUB.md`. Stubs should be flagged in `manifests/sources.csv` with `status=stub`.

## Architecture Patterns

### Static Markdown Index Pattern

**What:** A single `.planning/CONTENT-INDEX.md` organized by category with path, description, item count, and `last-updated` date per section.

**Why static:** No runtime dependencies. Consumable by any future agent, Codex session, or Obsidian viewer without tooling. Matches all other `.planning/*.md` docs.

**Structure per section:**
```markdown
## [Category]
**Path:** `category/`
**Last updated:** YYYY-MM-DD
**Items:** N files

| File | Description | Status |
|------|-------------|--------|
| `file.md` | One-liner | compiled/stub/draft |
```

**Freshness:** Each section header carries a `**Last updated:**` date set when the section is written or reviewed. Manual process — scripts are out of scope for this phase.

### Two-Tier Transcript Placement

```
logs/                          ← workspace-level outputs
  ingest-log.md                  (existing)
  <task-output>.md               (new GSD/Codex outputs)

tools/<tool-name>/logs/        ← tool-local outputs
  <session-output>.md
```

**Rule:** Workspace logs are for GSD execution logs, Codex session outputs, and cross-tool task results. Tool logs are scoped to a specific tool's operation. This rule lands in `WORKFLOW-CONVENTIONS.md`.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Content index freshness | Automated refresh script | Manual freshness dates in markdown | P3 scope; script depends on index being stable first |
| Duplicate detection | Custom grep scanner | Manual review using manifest + scan | 90 files — trivial; automation premature |
| Git ignore | Custom script | Standard `.gitignore` | Platform-native |
| Secret audit | New tooling | KG-302 (P3 backlog) | Out of scope this phase |

**Key insight:** This phase is documentation work. The output is markdown files. Custom tooling adds complexity without benefit at this scale.

## Common Pitfalls

### Pitfall 1: Over-indexing
**What goes wrong:** Writing a content index so exhaustive it becomes a maintenance burden.
**Why it happens:** Temptation to list every file.
**How to avoid:** Index at category level with item counts; only break down to individual files for content types where individual entries add navigability value (papers, books, knowledgeforge). Algorithms and concepts are well-named; count + path is enough.

### Pitfall 2: Confusing source and compiled content
**What goes wrong:** Agent updates a compiled note as if it were a source.
**Why it happens:** No clear signal in the index distinguishing source material (preserve-only) from compiled notes (can update).
**How to avoid:** CONTENT-INDEX should carry a `Type: source | compiled | operational` column. Mirror `DATA-CATALOG.md` classification.

### Pitfall 3: Secret exposure in stale artifact report
**What goes wrong:** Documenting `system/generated-secrets/` contents in a planning doc.
**Why it happens:** Thorough audit mentality.
**How to avoid:** Flag path and risk level only. Never list filenames inside secrets dirs. This is documented as HIGH risk in stale artifact table above — path only, no contents.

### Pitfall 4: Git init during execution
**What goes wrong:** Running `git init` during content index tasks because it's mentioned in CONTEXT.md.
**Why it happens:** Context.md mentions git but flags it as "plan-step input, not execution scope."
**How to avoid:** Git init must be its own explicitly named plan step so it can be reviewed before running. Do not include in content-index or convention tasks.

## Environment Availability

Step 2.6: All work is pure markdown file creation and editing. No external dependencies. **SKIPPED (no external dependencies).**

## Validation Architecture

> `nyquist_validation: true` — section required.

### Test Framework
| Property | Value |
|----------|-------|
| Framework | None — documentation phase, no code execution |
| Config file | n/a |
| Quick run command | `ls .planning/CONTENT-INDEX.md && grep -c "^\|" .planning/CONTENT-INDEX.md` |
| Full suite command | Same — verify file exists and has table rows |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| KG-201 | CONTENT-INDEX.md exists with all 9 categories | smoke | `test -f .planning/CONTENT-INDEX.md` | ❌ Wave 0 |
| KG-202 | Each category section has Last-updated date | smoke | `grep -c "Last updated" .planning/CONTENT-INDEX.md` | ❌ Wave 0 |
| KG-203 | Stale artifact report appears in CONTENT-INDEX or planning doc | manual | Read stale section | ❌ Wave 0 |
| KG-204 | Naming conventions documented in CONTENT-INDEX or new doc | smoke | `grep -c "pattern\|convention" .planning/CONTENT-INDEX.md` (case-insensitive) | ❌ Wave 0 |
| KG-205 | WORKFLOW-CONVENTIONS.md has transcript placement section | smoke | `grep -c "transcript\|Task Output\|logs/" .planning/WORKFLOW-CONVENTIONS.md` | ❌ needs update |

### Wave 0 Gaps
- [ ] `.planning/CONTENT-INDEX.md` — does not exist (KG-201, KG-202, KG-203, KG-204)
- [ ] Update `.planning/WORKFLOW-CONVENTIONS.md` — add transcript/output placement section (KG-205)

*(CONTENT-INDEX.md is the primary deliverable; validation is file existence + basic content checks.)*

## Security Domain

> `security_enforcement` not set → treat as enabled.

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | n/a — local file ops |
| V3 Session Management | no | n/a |
| V4 Access Control | no | n/a |
| V5 Input Validation | no | no user input |
| V6 Cryptography | no | no secrets generated |

### Known Threat Patterns for Documentation Phases

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Secret leakage via audit | Information Disclosure | List secret dir paths only; never filenames or contents inside secret dirs |
| Orphaned credential files | Information Disclosure | `system/generated-secrets/` identified — flag, do not expose; recommend explicit cleanup plan |

## Runtime State Inventory

> Not a rename/refactor/migration phase — no runtime state changes required.

**Nothing to migrate.** Phase 5 creates new docs and updates one existing doc (WORKFLOW-CONVENTIONS.md). No data stored in databases, no OS-registered state, no secrets affected.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | `raw/` inbox, web, assets are intentionally empty (gitkeep only) | Content Inventory | If files exist that weren't scanned, CONTENT-INDEX will be incomplete — low risk, raw is intake |
| A2 | `tools/TightVNC*` dirs are safe to classify as stale (no active use) | Stale Artifacts | If VNC is still in use, cleanup recommendation is wrong — mitigated by "requires explicit approval before cleanup" policy |
| A3 | `system/generated-secrets/` contains actual live credentials | Stale Artifacts | If files are outdated/rotated, risk level is lower — conservative HIGH rating is appropriate regardless |

## Open Questions

1. **Git initialization timing**
   - What we know: CONTEXT.md flags git init as a plan-step input requiring review before execution.
   - What's unclear: Which wave does git init belong in — before or after CONTENT-INDEX.md is written?
   - Recommendation: Wave 1 task for git init so CONTENT-INDEX.md can be committed immediately after.

2. **Stale artifact cleanup approval**
   - What we know: Per WORKSPACE-MAP.md, `tmp-*` and unclassified artifacts require explicit approval before cleanup.
   - What's unclear: Is Phase 5 the right place to ask for cleanup approval, or is this a separate cleanup phase?
   - Recommendation: Surface the stale artifact list in CONTENT-INDEX.md and let Jim decide in the plan review.

## Sources

### Primary (HIGH confidence)
- Direct filesystem scan of `C:\Users\j_car\KnowledgeGraph` — 2026-04-30
- `.planning/phases/05-workspace-intelligence/05-CONTEXT.md` — locked decisions
- `.planning/WORKSPACE-MAP.md` — directory classification
- `.planning/DATA-CATALOG.md` — data policy
- `.planning/WORKFLOW-CONVENTIONS.md` — existing conventions
- `.planning/SCALE-REFINEMENT-BACKLOG.md` — KG-201 through KG-205 definitions
- `manifests/sources.csv` — 13 registered sources

### Secondary (MEDIUM confidence)
- Naming conventions reverse-engineered from 90+ existing files — no docs exist, but patterns are consistent and unambiguous

### Tertiary (LOW confidence)
- None

## Metadata

**Confidence breakdown:**
- Content inventory: HIGH — direct filesystem scan
- Naming conventions: HIGH — reverse-engineered from 90+ consistent existing files
- Stale artifacts: HIGH — verified by ls and find
- Architecture (static markdown): HIGH — matches established `.planning/` pattern
- Pitfalls: MEDIUM — derived from workspace structure analysis

**Research date:** 2026-04-30
**Valid until:** 2026-05-30 (stable static-doc domain; content counts change if notes are added)
