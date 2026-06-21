---
type: knowledgeforge
status: active
source_ids:
  - SRC-001
  - SRC-009
  - SRC-011
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases:
  - KnowledgeForge
tags:
  - knowledgeforge
---
# KnowledgeForge — Architecture Overview

A domain-agnostic knowledge graph engine. Any structured data → queryable graph → emergent inference.

**Build location:** `C:\Users\j_car\KnowledgeGraph\`

---

## The 5 Layers

```
┌─────────────────────────────────────────┐
│  5. QUERY API  (FastAPI + Cypher)       │
├─────────────────────────────────────────┤
│  4. INFERENCE ENGINE (rules + GNN)      │
├─────────────────────────────────────────┤
│  3. EMBEDDING LAYER (Node2Vec → ChromaDB│
├─────────────────────────────────────────┤
│  2. GRAPH STORE (Neo4j)                 │
├─────────────────────────────────────────┤
│  1. INGESTION LAYER (domain adapters)   │
└─────────────────────────────────────────┘
```

---

## Science Behind Each Layer

| Layer | Grounded By |
|-------|-------------|
| Ingestion (triples) | [[Triple (S-P-O)]] · [[Bordes 2013 - TransE]] |
| Graph Store (typed edges) | [[Heterogeneous Information Network]] · [[Schlichtkrull 2018 - R-GCN]] |
| Embeddings (Node2Vec) | [[Node2Vec]] · [[Grover 2016 - Node2Vec]] |
| Inference (GNN) | [[Graph Neural Network]] · [[Battaglia 2018 - Graph Networks]] |
| Query (Cypher) | [[Building Knowledge Graphs - Barrasa & Webber]] |

---

## Domain-Agnostic Design

New domain = new YAML schema + adapter subclass. No code changes to the engine.

```yaml
domain: movies
nodes:
  - entity: Movie
  - entity: Person
edges:
  - type: ACTED_IN
  - type: DIRECTED_BY
```

See: [[KF - Adapter Layer]]

---

## The Core API

```python
forge = KnowledgeForge(neo4j_uri="bolt://localhost:7687")
forge.load_schema("schemas/movies.yaml")
forge.ingest(DictAdapter(data))
forge.embed()       # Node2Vec → ChromaDB
forge.infer()       # rules + link prediction

forge.query("MATCH (p:Person)-[:ACTED_IN]->(m) RETURN p.name")
forge.similar("movie:shawshank", n=5)
forge.path("person:morgan_freeman", "person:tim_robbins")
```

---

## Links
[[KF - Triple Primitive]] · [[KF - Adapter Layer]] · [[KF - Embedding Pipeline]] · [[KF - Inference Engine]] · [[KF - Query API]]
[[Knowledge Graph]] · [[Graph Neural Network]] · [[Emergent Knowledge]]
**Papers:** [[Battaglia 2018 - Graph Networks]] · [[Building Knowledge Graphs - Barrasa & Webber]]
