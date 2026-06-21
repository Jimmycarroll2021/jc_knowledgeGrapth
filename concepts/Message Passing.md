---
type: concept
status: active
source_ids:
  - SRC-001
  - SRC-003
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Message Passing

The fundamental computation in [[Graph Neural Network|GNNs]]. Nodes exchange information with their neighbours iteratively, allowing each node to build a representation that encodes its local graph structure.

---

## The Algorithm

For each layer l:

**Step 1 — Message:** Each edge (u→v) computes a message:
```
m_{u→v}^(l) = MSG( h_u^(l), h_v^(l), e_{uv} )
```

**Step 2 — Aggregate:** Each node collects messages from neighbours:
```
M_v^(l) = AGG({ m_{u→v}^(l) : u ∈ N(v) })
```

**Step 3 — Update:** Node updates its own representation:
```
h_v^(l+1) = UPDATE( h_v^(l), M_v^(l) )
```

Repeat L times. After L layers, each node "knows" its L-hop neighbourhood.

---

## Aggregation Choices

| Method | How | Used In |
|--------|-----|---------|
| Mean | Average of neighbours | [[GCN]], [[GraphSAGE]] |
| Max | Element-wise max | [[GraphSAGE]] |
| Sum | Sum of neighbours | GIN |
| Attention | Weighted by learned importance | [[GAT]] |
| LSTM | Sequential over neighbours | [[GraphSAGE]] |

---

## Why Depth Matters

- **L=1**: each node knows its direct neighbours
- **L=2**: each node knows neighbours-of-neighbours
- **L=3**: 3-hop neighbourhood
- **L=k**: k-hop neighbourhood → more context, more computation

Deeper = more expressive, but risks **over-smoothing** (all nodes become similar).

---

## Connection to the Triple Primitive

In a [[Triple (S-P-O)]] graph, message passing over typed edges requires different aggregations per relation type. This is exactly what [[R-GCN]] implements:

```
h_v^(l+1) = σ( Σ_r Σ_{u∈N_r(v)} (1/c_{v,r}) W_r^(l) h_u^(l) + W_0^(l) h_v^(l) )
```

Each relation type r gets its own weight matrix W_r.

---

## Links
[[Graph Neural Network]] · [[GCN]] · [[GraphSAGE]] · [[GAT]] · [[R-GCN]] · [[Triple (S-P-O)]] · [[Node Embedding]]
