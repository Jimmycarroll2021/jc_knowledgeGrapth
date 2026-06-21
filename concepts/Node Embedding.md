---
type: concept
status: active
source_ids:
  - SRC-003
  - SRC-006
  - SRC-007
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Node Embedding

A **node embedding** is a dense, low-dimensional vector representation of a node that encodes its structural position and/or features within the graph.

```
Node v  →  h_v ∈ ℝ^d   (typically d = 64, 128, or 256)
```

---

## Why Embeddings?

Graphs can't be directly fed to most ML models. Embeddings:
- Convert discrete graph structure into continuous vector space
- Preserve neighbourhood relationships (similar nodes → similar vectors)
- Enable similarity search, clustering, and downstream prediction
- Allow arithmetic: `Paris - France + Italy ≈ Rome` ([[Triple (S-P-O)]])

---

## Methods

### Shallow (lookup table)
- **[[Node2Vec]]** — biased random walk + Word2Vec
- **DeepWalk** — uniform random walk + Word2Vec
- **LINE** — preserves 1st and 2nd order proximity
- Limitation: **transductive** — can't embed unseen nodes

### Deep (computed by GNN)
- **[[GCN]]** — spectral convolution aggregation
- **[[GraphSAGE]]** — inductive neighbourhood sampling
- **[[GAT]]** — attention-weighted aggregation
- Advantage: **inductive** — embed new nodes at inference time

### Knowledge Graph Specific
- **[[TransE]]** — h + r ≈ t (translation)
- **RotatE** — relation as rotation in complex space
- **DistMult** — bilinear scoring

---

## What Good Embeddings Capture

**Homophily:** Connected nodes get similar embeddings (community structure)
**Structural equivalence:** Nodes with similar roles get similar embeddings (even if not connected)

[[Node2Vec]]'s p and q parameters control this tradeoff:
- Low p → BFS-like → homophily
- Low q → DFS-like → structural equivalence

---

## In KnowledgeForge

Embeddings are computed by Neo4j GDS Node2Vec, written back to node properties, then mirrored to ChromaDB for similarity search.

```python
forge.embed()  # triggers Node2Vec → writes 128-dim vectors to all nodes
forge.similar("property:123", n=10)  # ChromaDB cosine similarity
```

See: [[KF - Embedding Pipeline]]

---

## Links
[[Graph Neural Network]] · [[Message Passing]] · [[Node2Vec]] · [[GCN]] · [[GraphSAGE]] · [[GAT]] · [[TransE]] · [[Link Prediction]] · [[KF - Embedding Pipeline]]
