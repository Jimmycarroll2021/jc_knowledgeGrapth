---
type: algorithm
status: active
source_ids:
  - SRC-005
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - algorithm
---
# GAT — Graph Attention Network

**GAT** (Veličković et al., 2018) introduced **attention mechanisms** to graph neural networks — letting the model learn *which neighbours matter most* without being told.

---

## Core Idea

Standard [[GCN]] uses uniform or degree-normalised aggregation — all neighbours contribute equally. But not all neighbours are equally informative.

GAT computes **attention coefficients** α_{ij} for each edge (i→j):
```
α_{ij} = softmax( LeakyReLU( a^T [W h_i || W h_j] ) )
```

Where:
- W = shared linear transformation
- a = attention weight vector (learned)
- || = concatenation
- softmax = normalise over all neighbours of i

Node update:
```
h'_i = σ( Σ_j α_{ij} W h_j )
```

---

## Multi-Head Attention

Like Transformers, GAT uses K independent attention heads:
```
h'_i = ||_{k=1}^K σ( Σ_j α_{ij}^k W^k h_j )
```

Multiple heads = multiple "views" of the neighbourhood → richer representations.

Final layer: average (not concatenate) the heads.

---

## Why Attention Matters

| Scenario | GCN | GAT |
|---------|-----|-----|
| Noisy neighbour | Equal weight (pollutes) | Low attention (ignored) |
| Informative neighbour | Equal weight | High attention (amplified) |
| Hub node | Divided by degree | Learned per-neighbour |

In a [[Knowledge Graph]]:
- An agent's SOLD_FOR edge to a suspicious sale gets low attention
- A LISTED_BY edge from a high-volume agent gets high attention

---

## Inductive Capability

GAT is **inductive** (like [[GraphSAGE]]):
- Attention is computed from node features, not graph structure
- New node arrives → compute attention from its features → instant embedding
- No retraining needed

See: [[Inductive Learning]]

---

## Results

State-of-the-art on:
- Cora, Citeseer, Pubmed citation networks (transductive)
- Protein-protein interaction (inductive — unseen test graphs)

---

## Relation to Transformers

The Transformer's self-attention is a special case of GAT where:
- Every node attends to every other node (complete graph)
- No graph structure imposed

GAT restricts attention to the **actual graph edges** → structural prior.

---

## Citation

```
Veličković, P., Cucurull, G., Casanova, A., Romero, A., Liò, P., & Bengio, Y. (2018).
Graph attention networks.
International Conference on Learning Representations (ICLR).
arXiv:1710.10903
```

---

## Links
[[Message Passing]] · [[Node Embedding]] · [[Attention Mechanism]] · [[GCN]] · [[GraphSAGE]] · [[R-GCN]] · [[Inductive Learning]] · [[Graph Neural Network]]

**Paper:** [[Velickovic 2018 - GAT]]
**People:** [[Petar Velickovic]]
