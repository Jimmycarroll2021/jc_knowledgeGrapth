---
type: concept
status: active
source_ids:
  - SRC-002
  - SRC-007
  - SRC-008
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Link Prediction

**Link prediction** is the task of predicting which edges *should* exist in a graph but are missing — either because they haven't been observed yet, or because the data is incomplete.

> "The graph knows things that no individual node does."

---

## Formal Definition

Given graph G = (V, E), predict the probability that a new edge (u, v) ∉ E should exist.

Equivalently: given a [[Triple (S-P-O)]] `(h, r, ?)`, predict the tail entity t.

---

## Why It Matters

Every [[Knowledge Graph]] is incomplete. Link prediction is how we fill the gaps:

| Domain | Missing link discovered |
|--------|------------------------|
| Drug discovery | Drug X **treats** Disease Y (BenevolentAI → baricitinib for COVID) |
| Real estate | Agent A **underquotes** Pattern Z (not explicit in data) |
| Biology | Gene A **interacts_with** Protein B |
| Fraud | Person A **controls** Shell Company B |
| Science | Paper A **contradicts** Claim B |

---

## Methods

### Similarity-based
- Common neighbours, Jaccard coefficient, Adamic-Adar
- Fast but shallow — no multi-hop reasoning

### Embedding-based
- **[[TransE]]**: score(h,r,t) = -||h + r - t||
- **DistMult**: score = h ⊙ r ⊙ t (dot product)
- **RotatE**: relation as rotation in complex space

### GNN-based
- **[[R-GCN]]**: encode entities with relational GCN, decode with DistMult
- **[[GraphSAGE]]** + decoder: inductive link prediction
- **Neo4j GDS** `gds.linkPrediction.pipeline`: end-to-end pipeline

---

## Evaluation Metrics

- **MRR** (Mean Reciprocal Rank): how high is the correct answer ranked?
- **Hits@K**: is the correct answer in the top K predictions?
- **AUC**: area under ROC curve for binary edge/no-edge

---

## In KnowledgeForge

The [[KF - Inference Engine]] runs link prediction as Track B:
- Trains on existing edges
- Predicts new edges with probability scores
- Stores predicted edges with `{inferred: true, confidence: float}`

```cypher
CALL gds.linkPrediction.pipeline.predict.stream('kg-graph', {
  modelName: 'kg-link-model',
  topN: 100,
  threshold: 0.5
})
```

---

## Links
[[Knowledge Graph]] · [[Triple (S-P-O)]] · [[Node Embedding]] · [[TransE]] · [[R-GCN]] · [[GraphSAGE]] · [[Emergent Knowledge]] · [[KF - Inference Engine]]

**Papers:** [[Bordes 2013 - TransE]] · [[Schlichtkrull 2018 - R-GCN]] · [[Hamilton 2017 - GraphSAGE]]
