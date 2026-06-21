---
type: concept
status: active
source_ids:
  - SRC-004
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Inductive Learning

**Inductive learning** in the graph context means the model can generate embeddings for **nodes it has never seen during training**.

Contrast with [[Transductive Learning]] where the graph is fixed.

---

## Why It Matters for Live Systems

A real-world knowledge graph is never static:
- New properties listed every day
- New agents enter the market
- New suburbs get data
- New drugs discovered

A **transductive** model ([[GCN]], [[Node2Vec]]) would require full retraining for every new node.

An **inductive** model ([[GraphSAGE]], [[GAT]]) learns *aggregation functions* — apply them to any new node's neighbourhood instantly.

---

## How GraphSAGE Does It

From [[Hamilton 2017 - GraphSAGE]]:

Instead of learning a fixed embedding per node, learn a function:
```
h_v = AGGREGATE( { h_u : u ∈ N(v) } )
```

At inference time for a **new node v**:
1. Sample k neighbours of v
2. Get their embeddings (already computed)
3. Aggregate → instant embedding for v

No retraining needed.

---

## Aggregator Options in GraphSAGE

| Aggregator | Method |
|-----------|--------|
| Mean | Mean of neighbour vectors |
| LSTM | Random-order LSTM over neighbours |
| Pooling | Max-pool after MLP transform |

---

## In KnowledgeForge

The embedding pipeline uses Neo4j GDS Node2Vec (transductive) for the initial bulk embedding. When new nodes arrive, [[GraphSAGE]]-style inductive inference handles them.

See: [[KF - Embedding Pipeline]]

---

## Links
[[Transductive Learning]] · [[GraphSAGE]] · [[GAT]] · [[Node Embedding]] · [[Graph Neural Network]] · [[KF - Embedding Pipeline]]

**Papers:** [[Hamilton 2017 - GraphSAGE]] · [[Velickovic 2018 - GAT]]
**People:** [[William Hamilton]]
