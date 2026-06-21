---
type: algorithm
status: active
source_ids:
  - SRC-007
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - algorithm
---
# R-GCN — Relational Graph Convolutional Network

**R-GCN** (Schlichtkrull et al., 2018) extends [[GCN]] to handle **typed, directed edges** — essential for real knowledge graphs where `TREATS ≠ CAUSES ≠ BINDS`.

---

## The Problem with Standard GCN

[[GCN]] uses a single adjacency matrix A and a single weight matrix W. All edges are treated identically.

In a [[Knowledge Graph]], edges have types (predicates). A `LISTED_BY` relationship is fundamentally different from a `SOLD_FOR` relationship. Standard GCN loses this distinction.

---

## R-GCN Propagation Rule

```
h_i^(l+1) = σ( Σ_r Σ_{j∈N_r(i)} (1/c_{i,r}) W_r^(l) h_j^(l)  +  W_0^(l) h_i^(l) )
```

Where:
- r = relation type (edge label)
- N_r(i) = neighbours of i connected by relation r
- W_r^(l) = **relation-specific** weight matrix for relation r at layer l
- W_0^(l) = self-connection weight
- c_{i,r} = normalisation constant (|N_r(i)| or learned)

**Each relation type gets its own weight matrix** → semantics preserved.

---

## Basis Decomposition (Scaling)

One W_r per relation type → too many parameters if relations are numerous.

R-GCN uses **basis decomposition** to constrain:
```
W_r^(l) = Σ_{b=1}^B a_{rb}^(l) V_b^(l)
```

- V_b^(l) = B shared basis matrices
- a_{rb}^(l) = relation-specific coefficients
- Reduces parameters from R×d² to B×d² + R×B

---

## Two Tasks

**Entity Classification:** R-GCN encoder → softmax at each node
```
h_i = R-GCN(G)
ŷ_i = softmax(W · h_i)
```

**Link Prediction (autoencoder):**
```
Encoder: h_i = R-GCN(G)               # entity representations
Decoder: score(s,r,o) = h_s^T diag(w_r) h_o   # DistMult scoring
```

---

## Results

- Entity classification: competitive on AIFB, MUTAG, BGS, AM datasets
- Link prediction: **+29.8% on FB15k-237** over DistMult baseline

The improvement comes from encoding neighbourhood context into entity representations before scoring.

---

## In KnowledgeForge

R-GCN is the GNN of choice for typed edge handling in the [[KF - Embedding Pipeline]]. Every edge in the schema has a type → R-GCN learns type-specific aggregation.

---

## Citation

```
Schlichtkrull, M., Kipf, T. N., Bloem, P., van den Berg, R., Titov, I., & Welling, M. (2018).
Modeling relational data with graph convolutional networks.
European Semantic Web Conference (ESWC).
arXiv:1703.06103
```

---

## Links
[[GCN]] · [[Message Passing]] · [[Knowledge Graph]] · [[Triple (S-P-O)]] · [[Heterogeneous Information Network]] · [[Link Prediction]] · [[Node Embedding]] · [[TransE]] · [[KF - Embedding Pipeline]]

**Paper:** [[Schlichtkrull 2018 - R-GCN]]
**People:** [[Thomas Kipf]]
