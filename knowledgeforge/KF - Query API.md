---
type: knowledgeforge
status: active
source_ids:
  - SRC-011
  - SRC-012
  - SRC-013
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - knowledgeforge
---
# KnowledgeForge — Query API

The query layer exposes the graph through clean Python methods and Cypher passthrough. Traversal, similarity, and path-finding in one interface.

---

## Python API

```python
forge = KnowledgeForge(neo4j_uri="bolt://localhost:7687")

# Raw Cypher
forge.query("MATCH (a:Agent)-[:LISTED_BY]-(p:Property) RETURN a.name, count(p)")

# Neighbours
forge.neighbours(id="agent:smith", edge_types=["LISTED_BY", "WORKS_FOR"])

# Shortest path
forge.path(from_id="person:morgan_freeman", to_id="person:tim_robbins", max_depth=4)

# Structural similarity (via ChromaDB embeddings)
forge.similar(id="movie:shawshank", n=10)

# Inferred edges only
forge.inferred(id="agent:smith", min_confidence=0.8)

# Community detection
forge.communities(entity_type="Suburb")
```

---

## Cypher Examples

**Find underquoting agents:**
```cypher
MATCH (a:Agent)-[:LISTED_BY]->(l:Listing)-[:LINKED_TO]->(s:Sale)
WHERE s.price_vs_guide_pct < -0.10
RETURN a.name, count(*) as underquote_count
ORDER BY underquote_count DESC
```

**Multi-hop: agents connected through shared agency and suburb:**
```cypher
MATCH (a1:Agent)-[:WORKS_FOR]->(ag:Agency)<-[:WORKS_FOR]-(a2:Agent),
      (a1)-[:LISTED_BY]->(p:Property)-[:LOCATED_IN]->(s:Suburb),
      (a2)-[:LISTED_BY]->(p2:Property)-[:LOCATED_IN]->(s)
WHERE a1 <> a2
RETURN a1.name, a2.name, ag.name, s.name
```

**Emergent discovery — what does path(A, B) reveal?:**
```cypher
MATCH path = shortestPath(
    (a:Property {id: 'prop:123'})-[*..6]-(b:Property {id: 'prop:456'})
)
RETURN path
```

---

## REST Endpoints (FastAPI)

```
GET  /kg/entity/{type}/{id}          → node + edges
GET  /kg/neighbours/{id}             → neighbourhood
GET  /kg/path?from=X&to=Y&depth=4   → shortest path
GET  /kg/similar/{type}/{id}?n=10   → embedding similarity
GET  /kg/inferred/{id}              → inferred edges
GET  /kg/communities/{type}         → clusters
POST /kg/query                       → raw Cypher (admin)
```

---

## Science Grounding

- Path finding → [[Combinatorial Generalization]] — following relation chains
- Similarity → [[Node Embedding]] + [[Node2Vec]]
- Community detection → [[Graph Neural Network]] clustering
- Inferred edges → [[Link Prediction]] + [[KF - Inference Engine]]

The query API makes [[Emergent Knowledge]] accessible to any application.

---

## Links
[[KF - Architecture Overview]] · [[KF - Inference Engine]] · [[KF - Embedding Pipeline]] · [[Emergent Knowledge]] · [[Link Prediction]] · [[Node Embedding]]
**Books:** [[Building Knowledge Graphs - Barrasa & Webber]]
