---
type: design
status: active
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
tags:
  - knowledgeforge
  - design
---
# KF - Entity Resolution

KnowledgeForge implements the Barrasa/Webber 3-phase entity resolution pipeline via `knowledgeforge/resolution/resolver.py`.

---

## Architecture

```
EntityResolver
├── Phase 1: Strong ID match (exact id comparison — O(1) per pair)
├── Phase 2: Weak ID match (string similarity on name/label — threshold configurable)
└── Phase 3: Structural match (WCC on SIMILAR edges — catches cross-source duplicates)
```

The resolver writes `SAME_AS` edges in Neo4j between aliases and canonical nodes. The first ID in each merge group becomes the golden record.

---

## Usage

```python
from knowledgeforge import KnowledgeForge

forge = KnowledgeForge("bolt://localhost:7687")

# Identify duplicate groups
groups = forge.resolve_entities_sync("Agent", threshold=0.85)
# groups = [["agent:abc", "agent:abc_pty_ltd"], ["agent:xyz", "agent:xyz_realty"]]

# Write SAME_AS edges
n = forge.merge_entities_sync(groups)
print(f"Merged {n} duplicate pairs")

# Query canonical
forge.query_sync("MATCH ()-[r:SAME_AS]->() RETURN count(r) AS aliases")
```

---

## Implementation: `resolution/resolver.py`

```python
class EntityResolver:
    def __init__(self, client: Neo4jClient, threshold: float = 0.85)

    async def resolve(self, entity_type: str) -> list[list[str]]
    # Returns merge groups — first element is canonical

    async def merge(self, groups: list[list[str]]) -> int
    # Writes SAME_AS edges; returns count of new edges

    async def canonical(self, entity_id: str) -> str
    # Follows SAME_AS chain to golden record
```

**Phase 2 similarity:** Jaro-Winkler on `name` or `label` property. Python `jellyfish` library (no extra Neo4j plugins needed).

**Phase 3 WCC:** Uses Neo4j GDS `gds.wcc.stream` on a temporary projected graph of SIMILAR edges above threshold. Nodes in the same component = same entity.

---

## Design Decisions

- **Threshold 0.85** is conservative by default — false positive merges corrupt all downstream queries (see [[Organising Principles]])
- **SAME_AS not DELETE** — aliases are kept in the graph, just linked to canonical. Original IDs remain queryable for source tracing
- **Run after ingest, before inference** — inference on unresolved duplicates multiplies errors

---

## Links

[[Entity Resolution]] · [[KF - Architecture Overview]] · [[Provenance]]
