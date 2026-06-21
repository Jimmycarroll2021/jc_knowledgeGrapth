# KnowledgeGraph

## What This Is

KnowledgeGraph is a local knowledge vault and project control plane under `C:\Users\j_car\KnowledgeGraph`. It contains research material, notes, manifests, scripts, system assets, and project tooling, including the Slack/Notion agent-team MVP under `tools/slack-agent-team`.

The `.planning` directory is the canonical GSD operating layer for this workspace. The current goal is to keep project context, requirements, roadmap phases, durable state, data maps, tool indexes, integration contracts, and operating decisions explicit enough that future agents can work without rediscovering the filesystem.

Update rules for this project live in `.planning/UPDATE-RULES.md`.

## Core Value

Make local project knowledge easy to find, trust, update, and turn into executable work.

## Requirements

### Validated

- KnowledgeGraph already acts as a local workspace for notes, papers, manifests, scripts, and tools.
- The Slack/Notion agent-team MVP exists at `tools/slack-agent-team` and has runtime data under `tools/slack-agent-team/data`.
- Project memory exists outside this repo in Claude memory notes, including the Slack agent team project record.

### Active

- [ ] Establish GSD planning files for the existing KnowledgeGraph workspace.
- [ ] Map the current workspace structure into durable project context.
- [ ] Identify canonical data locations for tools, notes, manifests, and runtime artifacts.
- [ ] Make the Slack/Notion agent-team project discoverable from KnowledgeGraph planning context.
- [ ] Define a maintainable roadmap for organizing and operating KnowledgeGraph.

### Out of Scope

- Rewriting existing notes, research, or tool code without a specific follow-up task.
- Moving or deleting data as part of initialization.
- Exposing secrets from `.env` files or local credential stores.
- Making git commits automatically.

## Context

Known top-level KnowledgeGraph areas include `.codex`, `.obsidian`, algorithms, books, concepts, knowledgeforge, logs, manifests, paper-notes, papers, people, raw, scripts, system, and tools.

The Slack/Notion agent-team project is a first-class tool project located at `tools/slack-agent-team`. Its main runtime database is `tools/slack-agent-team/data/agent_team.db`; this is runtime state, not planning source. Its Notion/Slack/GitHub/OpenAI configuration is in `tools/slack-agent-team/.env`; planning docs may document key names only, never secret values.

Phase 1 scope is planning-foundation hardening only. It does not modify app code, runtime databases, source notes, external project files, or integration credentials.

The PropertyPeek control-plane data referenced by the agent-team project lives outside KnowledgeGraph at `C:\Users\j_car\Pi-Sync\clawd\projects\propertypeek2.0\Master Plan\Agile`.

GSD has been installed locally for Codex under `.codex` in this workspace.

## Constraints

- **Local-first:** Project state and artifacts should remain usable from the local filesystem.
- **Secrets:** Tokens and credentials must stay in `.env` or credential stores and should not be copied into planning docs.
- **Existing data:** Initialization must not move, delete, or rewrite existing KnowledgeGraph content.
- **Runtime:** GSD is installed locally for Codex, so new skills may require a fresh Codex session to become automatically available.
- **Git:** Planning docs are not committed automatically unless explicitly requested.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Install GSD locally in KnowledgeGraph | Keeps GSD project context scoped to this workspace | Pending |
| Initialize `.planning` manually from the GSD workflow | Current session cannot auto-load newly installed Codex skills | Pending |
| Treat KnowledgeGraph as brownfield | Existing directories, tools, and data already exist | Pending |
| Keep planning docs uncommitted | User did not request git operations | Pending |
| Use `.planning` as canonical GSD operating layer | Prevents hidden agent memory from becoming the source of truth | Pending |

---
*Last updated: 2026-04-30 after executing Phase 1 planning-foundation hardening*
