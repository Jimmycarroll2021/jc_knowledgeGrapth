---
type: paper-note
status: active
source_ids:
  - SRC-003
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - paper
---
# Kipf & Welling 2016 — Semi-Supervised Classification with Graph Convolutional Networks

**Authors:** Thomas N. Kipf, Max Welling
**Venue:** ICLR 2017
**Institution:** University of Amsterdam
**arXiv:** https://arxiv.org/abs/1609.02907
**File:** `papers/03_gcn_kipf_welling_2016.md`

---

## One-Line Summary

Efficient graph convolutions via first-order spectral approximation — semi-supervised node classification that scales linearly in graph edges.

---

## Two Contributions

1. **Propagation rule**: H^(l+1) = σ(D̃^{-1/2} Ã D̃^{-1/2} H^(l) W^(l))
2. **Semi-supervised use case**: train on 20 labels per class, classify thousands of unlabelled nodes

The unlabelled nodes benefit from labelled neighbours through graph structure — the graph IS the regulariser.

---

## Spectral → Spatial Translation

Starting from spectral graph convolutions (Fourier domain, O(N²)):
- Approximate with Chebyshev polynomials (Defferrard 2016)
- Truncate to K=1 (1-hop neighbourhood)
- Renormalise → the GCN propagation rule

Result: O(|E|) complexity — linear in number of edges.

---

## The Renormalisation Trick

Adding self-loops (Ã = A + I) and symmetric normalisation (D̃^{-1/2} Ã D̃^{-1/2}):
- Prevents vanishing/exploding gradients
- Ensures stable training
- Is the most important implementation detail

---

## Benchmark Results

| Dataset | Nodes | Labels | GCN accuracy |
|---------|-------|--------|-------------|
| Cora | 2,708 | 140 | 81.5% |
| Citeseer | 3,327 | 120 | 70.3% |
| Pubmed | 19,717 | 60 | 79.0% |

Using only 140 labels (5.2% of data) to classify 2,708 nodes.

---

## Legacy

30,000+ citations. Foundation of [[GraphSAGE]], [[GAT]], [[R-GCN]], and essentially all modern GNNs.

---

## Links
[[GCN]] · [[Message Passing]] · [[Node Embedding]] · [[GraphSAGE]] · [[GAT]] · [[R-GCN]] · [[Transductive Learning]]
**People:** [[Thomas Kipf]]
