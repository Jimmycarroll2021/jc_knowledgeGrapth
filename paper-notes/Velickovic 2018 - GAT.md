---
type: paper-note
status: active
source_ids:
  - SRC-005
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - paper
---
# Veličković et al. 2018 — Graph Attention Networks (GAT)

**Authors:** Petar Veličković, Guillem Cucurull, Arantxa Casanova, Adriana Romero, Pietro Liò, Yoshua Bengio
**Venue:** ICLR 2018
**Institution:** Cambridge, UAB, Mila/Montreal
**arXiv:** https://arxiv.org/abs/1710.10903
**File:** `papers/05_gat_velickovic_2018.md`

---

## One-Line Summary

Not all neighbours are equal — attention mechanisms let the model learn which edges carry signal.

---

## Problem with GCN

[[GCN]] aggregates neighbours with fixed, structure-dependent weights (1/degree). This:
- Ignores feature content
- Treats a noisy neighbour = an informative neighbour
- Requires knowing graph structure at training time (transductive)

---

## GAT's Solution

**Learned attention coefficients** α_{ij}:

```
e_{ij} = LeakyReLU( a^T [W h_i || W h_j] )
α_{ij} = exp(e_{ij}) / Σ_{k∈N(i)} exp(e_{ik})
h'_i = σ( Σ_{j∈N(i)} α_{ij} W h_j )
```

The model learns **which neighbours to trust** based on feature similarity.

---

## Multi-Head Attention

K independent attention heads computed in parallel:
```
h'_i = ||_{k=1}^K σ( Σ_j α_{ij}^k W^k h_j )
```

Final layer: average (not concat) → output dimension stays d.

---

## Results

| Dataset | GAT improvement |
|---------|----------------|
| Cora | 83.0% accuracy (vs 81.5% GCN) |
| Citeseer | 72.5% (vs 70.3% GCN) |
| PPI (inductive) | 97.3% micro-F1 (vs 97.0% GraphSAGE) |

State-of-the-art on all four benchmarks at publication.

---

## Connection to Transformers

The Transformer's self-attention is GAT on a **complete graph** (all nodes attend to all). GAT restricts attention to **graph edges** — adds the structural prior.

This makes [[GAT]] the bridge between sequence models and graph models.

---

## Links
[[GAT]] · [[Attention Mechanism]] · [[Message Passing]] · [[GCN]] · [[GraphSAGE]] · [[Inductive Learning]] · [[Node Embedding]]
**People:** [[Petar Velickovic]]
