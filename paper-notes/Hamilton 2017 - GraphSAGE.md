---
type: paper-note
status: active
source_ids:
  - SRC-004
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - paper
---
# Hamilton et al. 2017 — Inductive Representation Learning on Large Graphs (GraphSAGE)

**Authors:** William L. Hamilton, Rex Ying, Jure Leskovec
**Venue:** NeurIPS 2017
**Institution:** Stanford University
**arXiv:** https://arxiv.org/abs/1706.02216
**File:** `papers/04_graphsage_hamilton_2017.md`

---

## One-Line Summary

Learn aggregation *functions* instead of fixed embeddings → works on unseen nodes at inference time.

---

## The Problem with Prior Work

All existing node embedding methods ([[Node2Vec]], [[GCN]], DeepWalk) are **transductive**:
- Train on fixed graph
- Embeddings exist only for training nodes
- New node → full retraining required

**Useless for production systems** where data changes constantly.

---

## GraphSAGE's Solution

Don't learn embeddings. Learn **aggregator functions**:

```python
def embed(v, graph, aggregators):
    for k in range(K):  # K layers
        for u in sample_neighbours(v):
            h_u = aggregators[k](neighbours(u))
        h_v = σ(W[k] · concat(h_v, h_neighbours))
    return h_v
```

At inference: apply the learned aggregators to any new node's neighbourhood.

---

## Aggregators Tested

1. **Mean aggregator**: mean of neighbour embeddings (≈ [[GCN]] but inductive)
2. **LSTM aggregator**: treat neighbours as sequence (random order)
3. **Pooling aggregator**: max-pool after MLP

Mean aggregator is fastest; pooling often best.

---

## Experiments

| Dataset | Task | GraphSAGE improvement |
|---------|------|----------------------|
| Citation networks | Node classification | +18-28% F1 vs transductive baselines |
| Reddit posts | Category prediction | +8% vs best baseline |
| Protein-protein interaction | Multi-graph generalisation | Works on unseen organisms |

**+51% average F1 improvement** over node features alone.

---

## Real-World Impact

- **PinSage** (Pinterest): GraphSAGE variant on 3 billion node graph, production recommendations
- Industry standard for inductive graph learning

---

## Links
[[GraphSAGE]] · [[Inductive Learning]] · [[Node Embedding]] · [[GCN]] · [[Message Passing]] · [[Link Prediction]]
**People:** [[William Hamilton]] · [[Jure Leskovec]]
