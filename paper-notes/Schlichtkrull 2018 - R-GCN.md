---
type: paper-note
status: active
source_ids:
  - SRC-007
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - paper
---
# Schlichtkrull et al. 2018 — Modeling Relational Data with Graph Convolutional Networks (R-GCN)

**Authors:** Michael Schlichtkrull, Thomas N. Kipf, Peter Bloem, Rianne van den Berg, Ivan Titov, Max Welling
**Venue:** ESWC 2018
**Institution:** University of Amsterdam, VU Amsterdam
**arXiv:** https://arxiv.org/abs/1703.06103
**File:** `papers/07_rgcn_schlichtkrull_2018.md`

---

## One-Line Summary

First paper to apply GCNs to multi-relational knowledge graph data — typed edges finally get their own weight matrices.

---

## Motivation

Knowledge bases store triples: (Baryshnikov, educated_at, Vaganova Academy).
We want to:
1. Predict missing triples (link prediction)
2. Classify entities (what type is Vaganova Academy?)

Standard [[GCN]] ignores edge types. Real KGs have dozens of relation types — each meaning something different.

---

## R-GCN Encoder

```
h_i^(l+1) = σ( Σ_r Σ_{j∈N_r(i)} (1/c_{i,r}) W_r^(l) h_j^(l) + W_0^(l) h_i^(l) )
```

One weight matrix W_r per relation type r. Entity representations encode **relational neighbourhood context**.

---

## Decoder for Link Prediction

R-GCN + DistMult decoder (autoencoder):
```
f(s, r, o) = h_s^T diag(w_r) h_o
```

The R-GCN encoder computes rich entity representations → DistMult scores triples.

---

## Basis Decomposition

To keep parameters tractable: decompose W_r as linear combination of B basis matrices V_b:
```
W_r = Σ_b a_{rb} V_b
```

Relations share bases — generalisation improves, parameters reduce.

---

## Key Results

- Entity classification: competitive on AIFB, MUTAG, BGS, AM
- Link prediction FB15k-237: **+29.8% over pure DistMult baseline**
- The encoder adds significant value — neighbourhood context matters

---

## Links
[[R-GCN]] · [[GCN]] · [[Knowledge Graph]] · [[Triple (S-P-O)]] · [[Heterogeneous Information Network]] · [[Link Prediction]] · [[TransE]]
**People:** [[Thomas Kipf]]
