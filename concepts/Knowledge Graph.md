---
type: concept
status: active
source_ids:
  - SRC-011
  - SRC-012
  - SRC-013
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Knowledge Graph

A **knowledge graph** is a directed, labelled multigraph where:
- **Nodes** = entities (people, places, concepts, properties)
- **Edges** = typed relationships between entities
- **Labels** = semantic meaning on both nodes and edges

The power: meaning lives in the edges, not the nodes. Insights live in the paths.

---

## Formal Definition

A knowledge graph G = (E, R, T) where:
- E = set of entities (nodes)
- R = set of relation types (edge labels)
- T ⊆ E × R × E = set of triples (facts)

Each triple is: **(head, relation, tail)** or **(subject, predicate, object)**

See: [[Triple (S-P-O)]]

---

## Why Graphs Beat Tables

| Structure | Joins needed | New insight from new data |
|-----------|-------------|--------------------------|
| Relational DB | n! for n hops | Requires schema change |
| Knowledge Graph | Native traversal | Every new edge creates new paths |

Nodes grow linearly → edges grow as **n²** → paths grow as **2ⁿ** → [[Emergent Knowledge]]

---

## Types of Knowledge Graphs

**Homogeneous** — one node type, one edge type (simple)
**Heterogeneous** — multiple node/edge types → [[Heterogeneous Information Network]]
**Temporal** — edges have time validity windows
**Probabilistic** — edges have confidence scores

---

## Key Operations

- **Link Prediction** → [[Link Prediction]] — what edges *should* exist?
- **Entity Classification** — what *type* is this node?
- **Path Finding** — how are A and B connected?
- **Community Detection** — which nodes cluster together?
- **Similarity Search** → [[Node Embedding]] — which entities are structurally similar?

---

## Completion & Inference

KGs are always **incomplete**. The goal is to infer missing triples.

Methods:
1. Rule-based: if A→B and B→C then A→C
2. Embedding-based: [[TransE]], [[GCN]], [[R-GCN]]
3. GNN-based: [[GraphSAGE]], [[GAT]]

---

## Real-World Examples

- **Freebase / Wikidata** — general world knowledge
- **Google Knowledge Graph** — powers search panels
- **BenevolentAI** — drug repurposing (predicted baricitinib for COVID)
- **AlphaFold2** → [[Jumper 2021 - AlphaFold2]] — protein structure as molecular graph
- **PropertyPeek** — properties, agents, suburbs, sales as a graph

---

## Links
[[Triple (S-P-O)]] · [[Graph Neural Network]] · [[Node Embedding]] · [[Link Prediction]] · [[Emergent Knowledge]] · [[Heterogeneous Information Network]] · [[KF - Architecture Overview]]

**Papers:** [[Battaglia 2018 - Graph Networks]] · [[Bordes 2013 - TransE]] · [[Schlichtkrull 2018 - R-GCN]]
**Books:** [[Building Knowledge Graphs - Barrasa & Webber]]
