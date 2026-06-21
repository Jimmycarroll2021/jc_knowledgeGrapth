---
type: concept
status: active
source_ids:
  - SRC-BARRASA2023
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: [KG Organising Principles, Just-Enough Semantics]
tags:
  - concept
  - design
  - architecture
---
# Organising Principles

The Barrasa & Webber organising principles are the pragmatic rules that distinguish well-engineered knowledge graphs from academic over-engineering. They close the gap between KG theory and production systems.

---

## 1. Schema as Contracts

A KG schema is not documentation — it's a **contract** between producers and consumers:
- Producers (scrapers, adapters) must emit triples that conform
- Consumers (queries, inference rules) can rely on what they'll find
- Violations rejected at the adapter boundary, not discovered at query time

This is why KF's `DomainSchema` validates at `load_schema()` time, not at `query()` time.

---

## 2. Just-Enough Semantics

Add only the semantics needed to answer your [[Competency Questions]]. Every extra concept in the schema:
- Adds maintenance burden
- Confuses LLMs trying to generate queries
- Creates more surface area for inconsistency

**The test:** if removing a schema element breaks no CQ, remove it.

---

## 3. Latency = Edges Traversed, Not Database Size

KG query performance is determined by the **number of edges traversed**, not the number of nodes in the DB. A graph with 1M nodes where your query touches 20 edges is faster than a table scan on 10K rows.

Implications:
- Design subgraph-local query patterns (anchor → k-hop, not full-graph scans)
- Avoid unbounded `MATCH (a)-[*]->(b)` — always set max depth
- Index on high-fan-out properties (suburb, agent, date)
- Community detection produces subgraphs that contain most relevant queries locally

---

## 4. MERGE Pitfalls

Neo4j `MERGE` is the upsert primitive but has a deadly failure mode: **partial MERGE** creates duplicate nodes.

```cypher
-- WRONG: if (a) exists but the pattern (a)-[r]->(b) doesn't,
-- this creates a NEW (a) instead of matching the existing one
MERGE (a:Person {name: "Alice"})-[:KNOWS]->(b:Person {name: "Bob"})

-- CORRECT: decompose into separate MERGEs
MERGE (a:Person {id: "person:alice"})
MERGE (b:Person {id: "person:bob"})
MERGE (a)-[:KNOWS]->(b)
```

KF's `neo4j_client.py` decomposes all upserts — always node MERGE first, then edge MERGE.

---

## 5. Provenance Everywhere

See [[Provenance]]. Every fact in a production KG should carry source + confidence + timestamp. This is not optional metadata — it's what separates a KG from a toy demo.

---

## 6. Entity Resolution Before Inference

Running inference rules on unresolved duplicates creates **multiplied errors** — the same logical entity generates separate (incorrect) inferred facts. Always resolve first, infer second.

See: [[Entity Resolution]]

---

## Links

[[Competency Questions]] · [[Ontology Design Patterns]] · [[SHACL]] · [[Provenance]] · [[Entity Resolution]]

**Books:** [[Building Knowledge Graphs - Barrasa & Webber]]
