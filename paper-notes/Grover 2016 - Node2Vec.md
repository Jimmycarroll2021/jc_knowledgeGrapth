---
type: paper-note
status: active
source_ids:
  - SRC-006
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - paper
---
# Grover & Leskovec 2016 — node2vec: Scalable Feature Learning for Networks

**Authors:** Aditya Grover, Jure Leskovec
**Venue:** KDD 2016
**Institution:** Stanford University
**arXiv:** https://arxiv.org/abs/1607.00653
**File:** `papers/06_node2vec_grover_2016.md`

---

## One-Line Summary

Biased random walks + Word2Vec = structural embeddings that capture both community membership and node roles, tunable via two parameters.

---

## The Flexibility Insight

Prior work (DeepWalk, LINE) uses rigid walk strategies that capture either homophily OR structural equivalence, not both.

Node2Vec introduces a **flexible** walk strategy with p and q parameters that interpolate between BFS and DFS exploration.

---

## p and q Parameters

**Return parameter p:** probability of returning to previous node
- p < 1: less likely to return → explores outward (DFS-like)
- p > 1: more likely to return → stays local (BFS-like)

**In-out parameter q:** probability of moving to unvisited nodes
- q < 1: DFS-like → discovers distant nodes, structural roles
- q > 1: BFS-like → explores local neighbourhood, community structure

---

## Multi-Label Classification Results

| Network | DeepWalk | LINE | node2vec |
|---------|----------|------|---------|
| BlogCatalog | 22.0 Macro-F1 | 18.1 | **22.4** |
| Wikipedia | 10.0 | 9.6 | **10.4** |

---

## Link Prediction Results

| Network | Spectral | DeepWalk | node2vec |
|---------|----------|----------|---------|
| Facebook | 63.5% AUC | 68.0% | **72.4%** |
| Protein-Protein | 71.5% | 72.0% | **68.3% (±1.4%)** |

---

## Legacy

Node2Vec is the **standard baseline** for graph embedding. Neo4j GDS implements it natively. Used in KnowledgeForge's [[KF - Embedding Pipeline]].

---

## Links
[[Node2Vec]] · [[Node Embedding]] · [[Random Walk]] · [[Transductive Learning]] · [[GCN]] · [[GraphSAGE]] · [[KF - Embedding Pipeline]]
**People:** [[Jure Leskovec]]
