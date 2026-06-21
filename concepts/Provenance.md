---
type: concept
status: active
source_ids:
  - SRC-BARRASA2023
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: [Lineage, Data Lineage, Triple Provenance]
tags:
  - concept
  - data-quality
  - audit
---
# Provenance

**Provenance** is the record of where a fact came from, who created it, when, and how it was derived. In a knowledge graph, every triple should carry provenance metadata — making the graph a fully auditable, queryable record of knowledge.

The principle: **every fact is a claim, and every claim needs a source.**

---

## Why Provenance Matters

A fact without provenance is a rumour:
- You can't distinguish scraped data from inferred data from user input
- You can't invalidate a bad source without knowing which triples it produced
- You can't debug a wrong inference without tracing its lineage
- You can't satisfy compliance requirements without an audit trail

---

## The 4 Provenance Dimensions (Barrasa & Webber)

| Dimension | What it answers | Example |
|-----------|----------------|---------|
| **Source** | Where did this fact come from? | `domain.com.au`, `ACTLIS`, `user_upload` |
| **Confidence** | How certain is this fact? | `0.95` (scraped), `0.60` (inferred) |
| **Timestamp** | When was this fact recorded? | `2026-04-21T09:30:00Z` |
| **Lineage** | What prior facts produced this? | `["csv_import_v3", "rule:CoOccurrence"]` |

All 4 should be stored on every edge in the graph, not just inferred ones.

---

## Storage Patterns

**On edges (recommended):**
```cypher
MATCH (a {id: $s})-[r:LISTED]->(b {id: $o})
SET r.source = "domain.com.au"
SET r.confidence = 0.95
SET r.created_at = datetime()
SET r.lineage = ["scrape:2026-04-21"]
```

**Named graph approach:** use graph_id to partition by source batch.

**Reification (avoid):** creates 4 extra nodes per fact — use only when no alternative.

---

## Provenance Queries

"Which triples came from Domain and have confidence > 0.9?"
```cypher
MATCH (a)-[r]-(b)
WHERE r.source = "domain.com.au" AND r.confidence > 0.9
RETURN a.id, type(r), b.id, r.created_at
```

"Trace the lineage of this inferred edge:"
```cypher
MATCH (a {id: "agent:x"})-[r:UNDERQUOTING_PATTERN {inferred: true}]->(b)
RETURN r.lineage, r.confidence, r.rule
```

---

## Inferred Triple Provenance

When inference rules fire, the inferred triple should carry the IDs of the source triples that triggered it. This creates a **lineage chain** traceable back to raw data:

```
raw_scrape → CoOccurrenceRule → inferred edge (lineage: ["t:abc123", "t:def456"])
```

---

## In KnowledgeForge

The `Triple` dataclass carries `source`, `lineage`, `created_at` (alongside existing `confidence`, `valid_from`, `valid_to`). All are stored as Neo4j edge properties. Query via:
```python
forge.trace_provenance_sync("agent:x", "LISTED", "property:123")
# → {"source": "domain.com.au", "confidence": 0.95, "lineage": [...]}
```

See: [[KF - Architecture Overview]] · [[Named Graphs]]

---

## Links

[[Named Graphs]] · [[SHACL]] · [[Entity Resolution]] · [[GraphRAG]] · [[Triple (S-P-O)]]

**Books:** [[Building Knowledge Graphs - Barrasa & Webber]]
