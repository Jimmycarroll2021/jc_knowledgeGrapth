---
type: algorithm
status: active
source_ids:
  - SRC-004
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - algorithm
---
# GraphSAGE — Graph Sample and Aggregate

**GraphSAGE** (Hamilton, Ying & Leskovec, 2017) introduced **inductive** node embedding — the model works on nodes it has never seen during training.

The key innovation: learn **aggregation functions**, not fixed node embeddings.

---

## Core Algorithm

```
For each node v:
  1. Sample k neighbours: S_v = SAMPLE(N(v), k)
  2. Aggregate neighbours:  h_N(v) = AGG({ h_u : u ∈ S_v })
  3. Concatenate + transform: h_v = σ( W · CONCAT(h_v, h_N(v)) )
  4. Normalise: h_v = h_v / ||h_v||
```

Repeat for L layers → L-hop neighbourhood captured.

---

## Why "Sample"?

For nodes with thousands of neighbours (hubs), aggregating all neighbours is expensive. GraphSAGE samples a **fixed-size** neighbourhood:
- Layer 1: sample k₁ neighbours
- Layer 2: sample k₂ neighbours of neighbours
- Total: k₁ × k₂ nodes per target node (constant cost)

---

## Aggregator Choices

| Aggregator | Equation | Notes |
|-----------|---------|-------|
| **Mean** | mean({ h_u }) | Simple, effective |
| **LSTM** | LSTM(random shuffle of { h_u }) | Sequential, ignores order |
| **Max-pool** | max(σ(W_pool h_u + b)) | Captures max-response features |

Mean aggregator ≈ [[GCN]] but inductive.

---

## Inductive vs Transductive

[[GCN]] and [[Node2Vec]] are **transductive** — the model sees the whole graph during training and can't embed unseen nodes.

GraphSAGE is **inductive** — it learns a function. New node arrives → sample its neighbours → aggregate → instant embedding. No retraining.

See: [[Inductive Learning]]

---

## Training

**Unsupervised loss** (for general embeddings):
```
J(z_u) = -log(σ(z_u^T z_v)) - Q·E_{v_n}[log(σ(-z_u^T z_{v_n}))]
```
"Nearby nodes should have similar embeddings; distant nodes should differ."

**Supervised**: standard cross-entropy on labelled nodes.

---

## Results

- 51% average improvement in F1 over node features alone
- Generalises to completely unseen graphs (protein-protein interaction)
- Used in Pinterest's recommendation system (PinSage, 3B nodes)

---

## In KnowledgeForge

GraphSAGE handles **new nodes** after the initial bulk embedding:
- Initial bulk: [[Node2Vec]] via Neo4j GDS
- Incremental: GraphSAGE-style inductive inference

See: [[KF - Embedding Pipeline]]

---

## Citation

```
Hamilton, W. L., Ying, R., & Leskovec, J. (2017).
Inductive representation learning on large graphs.
Advances in Neural Information Processing Systems (NeurIPS), 30.
arXiv:1706.02216
```

---

## Links
[[Inductive Learning]] · [[Message Passing]] · [[Node Embedding]] · [[GCN]] · [[GAT]] · [[Link Prediction]] · [[KF - Embedding Pipeline]]

**Paper:** [[Hamilton 2017 - GraphSAGE]]
**People:** [[William Hamilton]] · [[Jure Leskovec]]
