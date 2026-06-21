---
type: paper-note
status: active
source_ids:
  - SRC-001
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - paper
---
# Battaglia et al. 2018 — Relational Inductive Biases, Deep Learning, and Graph Networks

**Authors:** Peter W. Battaglia et al. (DeepMind, Google Brain, MIT, U. Edinburgh)
**Venue:** arXiv preprint (widely cited, ~10k citations)
**arXiv:** https://arxiv.org/abs/1806.01261
**File:** `papers/01_graph_networks_deepmind_2018.md`

---

## One-Line Summary

The theoretical foundation: proves graphs are the correct inductive bias for relational data and unifies all GNN variants under one framework.

---

## Core Argument

Current deep learning (CNNs, RNNs) lacks [[Combinatorial Generalization]] — the ability to construct new inferences from known building blocks.

The solution: **[[Relational Inductive Bias]]** — assume the world is made of entities and relations. Graphs encode this naturally.

> "We argue that combinatorial generalization must be a top priority for AI to achieve human-like abilities, and that structured representations and computations are key."

---

## The Graph Network Framework

A **Graph Network (GN) block** has three update functions and three aggregation functions:

```
φ^e: (e_k, v_{r_k}, v_{s_k}, u) → e'_k     # edge update
φ^v: (ē'_i, v_i, u) → v'_i                 # node update
φ^u: (ē', v̄', u) → u'                      # global update

ρ^{e→v}: E'_i → ē'_i                       # edge→node aggregation
ρ^{v→u}: V' → v̄'                           # node→global aggregation
ρ^{e→u}: E' → ē'                           # edge→global aggregation
```

**Every GNN is a special case** of this framework:
- [[GCN]]: φ^e = identity, ρ^{e→v} = normalised sum
- [[GraphSAGE]]: φ^e = identity, ρ^{e→v} = mean/LSTM/max
- [[GAT]]: φ^e = attention, ρ^{e→v} = attention-weighted sum

---

## Key Claims

1. **Graphs are the universal relational data structure** — social networks, physical systems, knowledge graphs, molecules, parse trees all map to graphs
2. **Relational reasoning requires relational representations** — you can't learn compositional rules from flat feature vectors
3. **Combinatorial generalisation is the benchmark** — the ability to compose known facts into new conclusions

---

## Why This Grounds KnowledgeForge

- Justifies the graph-centric architecture
- The GN framework describes exactly what the [[KF - Inference Engine]] implements
- The "entities and relations" abstraction = our [[Triple (S-P-O)]] primitive

---

## Links
[[Peter Battaglia]] · [[Relational Inductive Bias]] · [[Combinatorial Generalization]] · [[Graph Neural Network]] · [[GCN]] · [[GraphSAGE]] · [[GAT]] · [[KF - Architecture Overview]]
