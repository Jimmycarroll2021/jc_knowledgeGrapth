---
type: concept
status: active
source_ids:
  - SRC-003
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Transductive Learning

**Transductive learning** in the graph context means the model trains on a **fixed, known graph** and can only make predictions for nodes that were present during training.

Contrast with [[Inductive Learning]] where the model generalises to unseen nodes.

---

## Transductive Models

- **[[GCN]]** — uses the full adjacency matrix A during training
- **[[Node2Vec]]** — learns one embedding vector per training node
- **DeepWalk** — same as Node2Vec

---

## The Problem

Real-world graphs are not static:
- New properties are listed every day
- New agents enter the market
- New users sign up

A transductive model requires **full retraining** to embed new nodes. In production, this is often impractical (retraining can take hours on large graphs).

---

## When Transductive Is Fine

If the graph changes infrequently and batch retraining is acceptable:
- Academic citation networks (new papers are rare)
- Historical analysis (graph is frozen)
- Offline training + periodic refresh

For KnowledgeForge's initial bulk embedding ([[KF - Embedding Pipeline]]):
- [[Node2Vec]] via Neo4j GDS handles the full graph once
- [[GraphSAGE]]-style mean aggregation handles incremental new nodes

---

## Links
[[Inductive Learning]] · [[GCN]] · [[Node2Vec]] · [[Node Embedding]] · [[GraphSAGE]] · [[KF - Embedding Pipeline]]
