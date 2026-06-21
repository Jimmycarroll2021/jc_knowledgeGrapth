---
type: algorithm
status: active
source_ids:
  - SRC-002
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - algorithm
---
# TransE — Translating Embeddings

**TransE** (Bordes et al., 2013) is the foundational knowledge graph embedding algorithm. It models relationships as translations in vector space.

**Core equation:** `h + r ≈ t`

Where h = head entity vector, r = relation vector, t = tail entity vector.

---

## The Insight

Relationships are **translations** in embedding space.

If `(Paris, capital_of, France)` holds, then:
```
Paris + capital_of ≈ France
```

And by algebra:
```
Berlin + capital_of ≈ Germany
Rome + capital_of ≈ Italy
```

The model generalises across all (city, capital_of, country) triples from one learned relation vector.

This is analogous to Word2Vec's famous: `King - Man + Woman ≈ Queen`

---

## Algorithm

**Training objective:** Minimise margin-based loss:
```
L = Σ_{(h,r,t)∈T} Σ_{(h',r,t')∈T'} [γ + d(h+r,t) - d(h'+r,t')]+
```

Where:
- T = set of correct triples
- T' = set of corrupted triples (replace h or t with random entity)
- γ = margin hyperparameter
- d = L1 or L2 distance
- [x]+ = max(0, x)

**Intuition:** Push valid triples close (h+r≈t), push corrupted triples far apart.

---

## Strengths & Weaknesses

| | Detail |
|--|--------|
| ✅ Simple | One vector per entity, one per relation |
| ✅ Scalable | Trained on 1M entities, 17M triples |
| ✅ Interpretable | Geometric meaning |
| ❌ 1-to-N relations | One head, many tails → single point can't satisfy all |
| ❌ Symmetric relations | h+r≈t but t+r≠h |
| ❌ Compositional relations | Can't handle A→B→C = A→C natively |

**Extensions that fix weaknesses:** TransH, TransR, RotatE, HAKE

---

## In KnowledgeForge

TransE grounds the [[Triple (S-P-O)]] primitive mathematically. The vector arithmetic `h + r ≈ t` is why triples are the right unit — they're algebraically meaningful.

The [[KF - Inference Engine]] uses embedding similarity (equivalent to TransE scoring) for link prediction.

---

## Citation

```
Bordes, A., Usunier, N., Garcia-Duran, A., Weston, J., & Yakhnenko, O. (2013).
Translating embeddings for modeling multi-relational data.
Advances in Neural Information Processing Systems (NeurIPS), 26.
```

---

## Links
[[Triple (S-P-O)]] · [[Node Embedding]] · [[Knowledge Graph]] · [[Link Prediction]] · [[R-GCN]] · [[GCN]]

**Paper:** [[Bordes 2013 - TransE]]
**People:** Antoine Bordes (Facebook AI Research)
