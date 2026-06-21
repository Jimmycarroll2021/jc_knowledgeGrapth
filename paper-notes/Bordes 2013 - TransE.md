---
type: paper-note
status: active
source_ids:
  - SRC-002
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - paper
---
# Bordes et al. 2013 — Translating Embeddings for Modeling Multi-relational Data (TransE)

**Authors:** Antoine Bordes, Nicolas Usunier, Alberto Garcia-Duran, Jason Weston, Oksana Yakhnenko
**Venue:** NeurIPS 2013
**Institution:** Université de Technologie de Compiègne + Google
**File:** `papers/02_transe_bordes_2013.md`

---

## One-Line Summary

Relationships as translations: if (h, r, t) holds then h + r ≈ t. Simple, scalable, foundational.

---

## Problem

**Multi-relational data**: directed graphs where nodes = entities, edges = typed relationships.
Knowledge bases (Freebase, WordNet) are incomplete — we want to predict missing facts.

---

## The TransE Model

```
Score(h, r, t) = -||h + r - t||
```

High score = valid triple. Low score = invalid triple.

**Training:** Margin-based loss with corrupted negative samples.

**Parameters:** One d-dimensional vector per entity + per relation.
- Freebase: 1M entities, 25k relations, 17M triples — still tractable

---

## Key Result

Translations are natural for **hierarchical relationships**:
- Parent-child relationship in a tree = translation on y-axis
- Siblings = close in x-axis (null translation = equivalence)

This geometric interpretation makes the model interpretable.

---

## Compared to Prior Work

| Model | Parameters | Performance |
|-------|-----------|-------------|
| RESCAL (tensor factorisation) | O(d²) per relation | Strong but expensive |
| SE (structured embeddings) | Two matrices per relation | Better, still O(d²) |
| **TransE** | **One vector per relation** | **Competitive, O(d)** |

---

## Why This Paper Matters

Every KG embedding method descends from TransE. It established:
1. The [[Triple (S-P-O)]] as the right representation unit
2. Vector space embedding of relations
3. Margin-based contrastive training
4. Scalability to real-world KG sizes

---

## Links
[[TransE]] · [[Triple (S-P-O)]] · [[Knowledge Graph]] · [[Node Embedding]] · [[Link Prediction]] · [[R-GCN]]
