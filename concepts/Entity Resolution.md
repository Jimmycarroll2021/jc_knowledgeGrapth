---
type: concept
status: active
source_ids:
  - SRC-BARRASA2023
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: [Entity Deduplication, Record Linkage, Deduplication]
tags:
  - concept
  - data-quality
---
# Entity Resolution

**Entity Resolution** (ER) is the process of identifying records that refer to the same real-world entity across different data sources, then merging them into a single canonical record. In a knowledge graph, the same person/property/company may appear under different IDs, spellings, or formats depending on the source.

Without ER: edges that should connect become dead ends. Queries return incomplete results. Emergent knowledge never surfaces.

---

## The 3-Phase Pipeline (Barrasa & Webber)

### Phase 1 — Strong ID Match
Match on globally unique identifiers that are shared across sources:
- ABN, ACN, GNAF address ID, land title reference
- Exact string match — no ambiguity, no threshold

### Phase 2 — Weak ID Match
Match on attributes that are usually but not always unique:
- Name + date of birth
- Address normalised to suburb + postcode
- Levenshtein / Jaro-Winkler similarity above threshold (e.g., 0.85)
- Block-and-compare (only compare within the same suburb to limit O(n²))

### Phase 3 — Structural Match
When IDs and attributes both fail, use graph structure:
- Two entities that share many of the same neighbours are likely the same
- Run **Weakly Connected Components (WCC)** on a temporary SIMILAR graph
- Nodes in the same WCC component = same real-world entity
- First node alphabetically (or highest-quality source) = canonical record

---

## Golden Records and SAME_AS Edges

After resolution, create `SAME_AS` edges between aliases and the canonical node:

```cypher
MATCH (a {id: "agent:john_smith_pty_ltd"}), (b {id: "agent:jsmith_real_estate"})
MERGE (a)-[:SAME_AS {canonical: true, confidence: 0.92, source: "phase2_name_match"}]->(b)
```

The canonical node = the **golden record**. All queries use the canonical ID.

---

## Blocking Strategies

Naive ER compares every pair: O(n²). Blocking reduces this:
- Phonetic blocking (Soundex) — group by how the name sounds
- Prefix blocking — only compare entities with the same first 3 chars
- Attribute blocking — only compare within the same entity type + suburb
- LSH (Locality-Sensitive Hashing) — approximate nearest neighbours at scale

---

## Evaluation

| Metric | Formula | Target |
|--------|---------|--------|
| Precision | TP / (TP + FP) | > 0.95 |
| Recall | TP / (TP + FN) | > 0.90 |
| F1 | harmonic mean | > 0.92 |

A false positive merge is worse than a missed match — merging two different people corrupts all downstream queries.

---

## In KnowledgeForge

`knowledgeforge/resolution/resolver.py` implements the 3-phase pipeline. Call via:
```python
groups = forge.resolve_entities_sync("Agent", threshold=0.85)
forge.merge_entities_sync(groups)
```

See: [[KF - Entity Resolution]] · [[Knowledge Graph]]

---

## Links

[[Provenance]] · [[Knowledge Graph]] · [[GraphRAG]] · [[Organising Principles]]

**Books:** [[Building Knowledge Graphs - Barrasa & Webber]]
