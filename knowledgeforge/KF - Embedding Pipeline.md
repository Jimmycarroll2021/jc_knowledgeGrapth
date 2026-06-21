---
type: knowledgeforge
status: active
source_ids:
  - SRC-003
  - SRC-004
  - SRC-006
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - knowledgeforge
---
# KnowledgeForge — Embedding Pipeline

Converts graph structure into dense vectors. Structural similarity becomes computable distance.

---

## Pipeline Steps

```
Neo4j graph (nodes + edges)
  ↓ Node2Vec (Neo4j GDS)
embedding property on each node (128-dim float array)
  ↓ ChromaDB mirror
collection: kg_{domain}_{entity_type}
  ↓ Similarity queries
similar nodes by cosine distance
```

---

## Node2Vec via Neo4j GDS

```python
async def run_node2vec(self, graph_name: str, entity_type: str):
    await self.client.run_cypher("""
        CALL gds.node2vec.write($graph_name, {
            embeddingDimension: 128,
            walkLength: 80,
            walksPerNode: 10,
            p: 1.0,
            q: 1.0,
            writeProperty: 'embedding'
        })
    """, {"graph_name": graph_name})
```

**Science grounding:** [[Node2Vec]] implements biased random walks → Word2Vec. The p/q parameters control homophily vs structural equivalence. See: [[Grover 2016 - Node2Vec]]

---

## ChromaDB Mirror

After Node2Vec writes embeddings to Neo4j node properties, mirror them to ChromaDB for fast similarity search:

```python
async def mirror_to_chroma(self, domain: str, entity_type: str):
    # Read embeddings from Neo4j
    results = await self.client.run_cypher(
        f"MATCH (n:{entity_type}) WHERE n.embedding IS NOT NULL "
        f"RETURN n.id, n.embedding, properties(n)"
    )
    # Upsert to ChromaDB
    collection = self.chroma.get_or_create_collection(
        f"kg_{domain}_{entity_type.lower()}"
    )
    collection.upsert(
        ids=[r["n.id"] for r in results],
        embeddings=[r["n.embedding"] for r in results],
        metadatas=[r["properties(n)"] for r in results]
    )
```

---

## Inductive Embeddings for New Nodes

[[Node2Vec]] is transductive — can't embed nodes added after training.

For new nodes: [[GraphSAGE]]-style neighbourhood aggregation:
```python
new_embedding = mean(embeddings_of_neighbours)
# Or with learned W: W @ mean(neighbours) + W_self @ h_self
```

Simple mean aggregation is adequate for most cases.

See: [[Inductive Learning]], [[GraphSAGE]]

---

## Similarity Queries

```python
results = collection.query(
    query_embeddings=[target_embedding],
    n_results=10,
    include=["metadatas", "distances"]
)
```

**Returns:** Top-N structurally similar entities. No explicit feature engineering. Similarity emerges from graph topology.

---

## Links
[[Node2Vec]] · [[Node Embedding]] · [[GraphSAGE]] · [[Inductive Learning]] · [[Transductive Learning]] · [[KF - Architecture Overview]] · [[KF - Inference Engine]]
**Papers:** [[Grover 2016 - Node2Vec]] · [[Hamilton 2017 - GraphSAGE]]
