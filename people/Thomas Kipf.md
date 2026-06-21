---
type: person
status: active
source_ids:
  - SRC-003
  - SRC-007
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - person
---
# Thomas Kipf

**Affiliation:** Google DeepMind (Research Scientist) — formerly University of Amsterdam
**Research area:** Graph neural networks, object-centric representation learning

---

## Key Contributions

- **[[Kipf 2016 - GCN]]** — Graph Convolutional Networks (30k+ citations)
- **[[Schlichtkrull 2018 - R-GCN]]** — Relational GCNs for knowledge graph completion
- Variational Graph Auto-Encoder (VGAE)
- Object-centric representation learning (IODINE, GENESIS)

---

## Impact

GCN is one of the most cited papers in machine learning. Kipf essentially created practical graph deep learning as a field. Every subsequent GNN paper builds on his spectral approximation insight.

---

## Practical Wisdom from GCN

The renormalisation trick (adding self-loops, symmetric normalisation) is deceptively simple but crucial — it prevents gradient issues in deep networks and is directly used in KnowledgeForge's graph normalisation.

---

## Links
[[GCN]] · [[R-GCN]] · [[Kipf 2016 - GCN]] · [[Schlichtkrull 2018 - R-GCN]] · [[Message Passing]] · [[Node Embedding]]
