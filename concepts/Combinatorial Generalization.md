---
type: concept
status: active
source_ids:
  - SRC-001
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Combinatorial Generalization

The ability to construct new inferences, predictions, and behaviours from known building blocks — *"infinite use of finite means"* (Humboldt, 1836; Chomsky, 1965).

This is the core motivation behind [[Graph Neural Network|GNNs]] and [[Knowledge Graph|knowledge graphs]].

> "Humans' capacity for combinatorial generalization depends critically on our cognitive mechanisms for representing structure and reasoning about relations." — [[Battaglia 2018 - Graph Networks]]

---

## Why Current AI Struggles

Standard deep learning (CNNs, Transformers) excels at pattern recognition but struggles with:
- Reasoning about **structured** relationships
- **Transferring** knowledge beyond training conditions
- Learning from **small amounts of experience**

These all require combinatorial generalization — composing known facts into new conclusions.

---

## How Graphs Enable It

A graph with N entities and R relation types can express **N² × R** possible relationships.
From those, path traversal generates **exponentially more** compound inferences.

Example with 3 known facts:
```
(A) --[is_a]--> (B)
(B) --[causes]--> (C)
(C) --[treated_by]--> (D)
```
Inferred: A --[potentially_treated_by]--> D  (never explicitly stated)

This is [[Emergent Knowledge]].

---

## The Role of Relational Inductive Bias

[[Relational Inductive Bias]] is what makes combinatorial generalisation possible in neural networks. By assuming the world is made of entities and relations, GNNs can:
- Learn rules that generalise across entity types
- Apply rules to unseen entity combinations
- Compose multi-hop reasoning chains

---

## Links
[[Relational Inductive Bias]] · [[Graph Neural Network]] · [[Knowledge Graph]] · [[Emergent Knowledge]] · [[Triple (S-P-O)]]

**Papers:** [[Battaglia 2018 - Graph Networks]]
**People:** [[Peter Battaglia]]
