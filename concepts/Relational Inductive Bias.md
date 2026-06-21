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
# Relational Inductive Bias

A **relational inductive bias** is an assumption baked into a learning architecture that entities interact through relations, and that these relations are the primary carriers of meaning.

Introduced formally in [[Battaglia 2018 - Graph Networks]] (DeepMind).

---

## What Is an Inductive Bias?

All learning algorithms make assumptions. These assumptions constrain the hypothesis space and make generalisation possible.

| Architecture | Inductive Bias |
|-------------|----------------|
| CNN | Spatial locality + translation invariance |
| RNN | Sequential order matters |
| Transformer | All positions can attend to all positions |
| **GNN** | **Entities interact through relations; structure matters** |

---

## Why Relational Bias Is Special

The world is **compositional**:
> "A key signature of human intelligence is the ability to make 'infinite use of finite means'" — Battaglia et al. 2018

A small set of entities + relations → infinite combinations of inferences.

This is [[Combinatorial Generalization]] — the ability to construct new inferences from known building blocks.

---

## Graphs Encode Relational Structure Natively

A table has no relational inductive bias — rows are independent.
A CNN has spatial bias — nearby pixels are related.
A **graph** has relational bias — nodes are related through their edges.

This means:
- The architecture learns **how** entities interact
- New entities added → relations generalise immediately
- Multi-hop reasoning is native, not a hack

---

## The Graph Network Framework

Battaglia et al. define three types of relational inductive bias strength:

| Module | Bias strength | Example |
|--------|-------------|---------|
| Fully connected | Weakest (all-to-all) | Transformer attention |
| Convolutional | Medium (local grid) | CNN |
| **Graph Network** | **Strongest (explicit relations)** | [[GCN]], [[GraphSAGE]], [[GAT]] |

---

## Connection to KnowledgeForge

The entire KnowledgeForge architecture is built on this bias:
- [[Triple (S-P-O)]] encodes the relational structure explicitly
- [[Message Passing]] respects edge types during aggregation
- [[R-GCN]] uses relation-specific weight matrices
- [[KF - Inference Engine]] reasons through typed paths

---

## Links
[[Combinatorial Generalization]] · [[Graph Neural Network]] · [[Message Passing]] · [[Triple (S-P-O)]] · [[Knowledge Graph]]

**Papers:** [[Battaglia 2018 - Graph Networks]]
**People:** [[Peter Battaglia]]
