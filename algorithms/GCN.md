---
type: algorithm
status: active
source_ids:
  - SRC-003
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - algorithm
---
# GCN — Graph Convolutional Network

**GCN** (Kipf & Welling, 2016) introduced efficient semi-supervised node classification via spectral graph convolutions approximated as layer-wise neighbourhood aggregation.

The paper that made GNNs practical.

---

## Core Equation

Layer-wise propagation rule:
```
H^(l+1) = σ( D̃^(-1/2) Ã D̃^(-1/2) H^(l) W^(l) )
```

Where:
- Ã = A + I (adjacency matrix + self-loops)
- D̃ = degree matrix of Ã
- H^(l) = node feature matrix at layer l
- W^(l) = trainable weight matrix at layer l
- σ = activation function (ReLU)

**Simplified:** Each node's new representation = weighted mean of its neighbours' representations.

---

## Spectral Motivation

GCN derives from spectral graph theory. A graph signal x convolved with filter g:
```
g ⋆ x = U g(Λ) U^T x
```

Where U = eigenvectors of graph Laplacian, Λ = eigenvalues.

Computing this is O(N²). GCN approximates it with Chebyshev polynomials truncated to 1st order → O(|E|) — linear in edges.

This is [[Message Passing]] with mean aggregation.

---

## Two-Layer Example (Node Classification)

```
Z = softmax( Ã ReLU( Ã X W^(0) ) W^(1) )
```

- X = input node features
- W^(0), W^(1) = learned weights
- Z = node class probabilities

Trained with cross-entropy on labelled nodes. **Semi-supervised** — unlabelled nodes benefit from labelled neighbours.

---

## Limitations

- **Transductive**: requires full graph at training time ([[Transductive Learning]])
- **Fixed graph**: can't embed unseen nodes → [[GraphSAGE]] fixes this
- **Symmetric**: can't distinguish incoming vs outgoing edges
- **Single relation type**: doesn't handle typed edges → [[R-GCN]] fixes this
- **Over-smoothing**: deep GCNs make all nodes similar

---

## Impact

- Cited 30,000+ times
- Foundation for [[GraphSAGE]], [[GAT]], [[R-GCN]]
- Enabled practical graph ML at scale
- [[Thomas Kipf]] also co-authored [[R-GCN]]

---

## Citation

```
Kipf, T. N., & Welling, M. (2017).
Semi-supervised classification with graph convolutional networks.
International Conference on Learning Representations (ICLR).
arXiv:1609.02907
```

---

## Links
[[Message Passing]] · [[Node Embedding]] · [[Graph Neural Network]] · [[GraphSAGE]] · [[GAT]] · [[R-GCN]] · [[Transductive Learning]] · [[Relational Inductive Bias]]

**Paper:** [[Kipf 2016 - GCN]]
**People:** [[Thomas Kipf]]
