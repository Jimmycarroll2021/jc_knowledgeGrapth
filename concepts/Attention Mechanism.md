---
type: concept
status: active
source_ids:
  - SRC-005
  - SRC-010
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Attention Mechanism

**Attention** allows a model to selectively focus on the most relevant parts of its input, assigning learned weights to different elements.

In graph context: attention lets each node decide which neighbours to trust.

---

## Self-Attention (Transformer)

```
Attention(Q, K, V) = softmax(QK^T / √d_k) V
```

Each query Q attends to all keys K, weighted by similarity. Values V are aggregated by those weights.

**Complete graph assumption** — every position attends to every other position.

---

## Graph Attention (GAT)

See [[GAT]]. Attention restricted to actual graph edges:
```
α_{ij} = softmax( LeakyReLU( a^T [W h_i || W h_j] ) )
```

Only neighbours j of node i participate in the attention sum. Graph structure constrains which attention weights exist.

---

## Why Attention > Uniform Aggregation

| Scenario | Uniform aggregation | Attention |
|---------|-------------------|-----------|
| Noisy neighbour | Pollutes representation | Low α → ignored |
| Informative outlier | Diluted by others | High α → amplified |
| Hub node | Divided by large degree | Learned per-neighbour |

---

## Multi-Head Attention

Run K attention functions in parallel → K different "views" of the neighbourhood → concatenate → richer representation.

Used in [[GAT]], Transformers, and the Evoformer in [[Jumper 2021 - AlphaFold2]].

---

## Links
[[GAT]] · [[Graph Neural Network]] · [[Message Passing]] · [[Velickovic 2018 - GAT]] · [[Jumper 2021 - AlphaFold2]]
**People:** [[Petar Velickovic]]
