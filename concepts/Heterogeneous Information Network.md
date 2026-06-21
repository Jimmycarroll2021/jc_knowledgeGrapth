---
type: concept
status: active
source_ids:
  - SRC-007
  - SRC-012
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Heterogeneous Information Network (HIN)

A **heterogeneous information network** (HIN) is a graph with **multiple types of nodes and/or edges**. Most real-world knowledge graphs are heterogeneous.

Contrast with a **homogeneous graph** where all nodes are the same type.

---

## Examples

**Academic HIN:**
- Node types: Paper, Author, Venue, Topic
- Edge types: WROTE, PUBLISHED_IN, CITES, ABOUT

**Biomedical HIN (Hetionet):**
- Node types: Gene, Drug, Disease, Pathway, Anatomy
- Edge types: TREATS, CAUSES, BINDS, PARTICIPATES_IN

**PropertyPeek HIN:**
- Node types: Property, Agent, Agency, Suburb, Sale, Listing
- Edge types: LISTED_BY, SOLD_FOR, LOCATED_IN, WORKS_FOR, BORDERED_BY

---

## Why Heterogeneity Matters

In a homogeneous graph, all edges mean the same thing → ambiguity.

In a HIN, edge types carry **semantic meaning**:
- `TREATS` ≠ `CAUSES` ≠ `BINDS`
- `LISTED_BY` ≠ `SOLD_FOR` ≠ `LOCATED_IN`

This semantic precision is what makes [[Link Prediction]] and [[Emergent Knowledge]] valuable.

---

## Meta-Paths

A **meta-path** is a sequence of edge types defining a relationship pattern:
```
Property --LISTED_BY--> Agent --WORKS_FOR--> Agency
```
Following meta-paths enables reasoning like:
"Properties listed by agents from the same agency tend to share pricing patterns."

---

## Algorithms for HINs

| Algorithm | Handles HINs? | How |
|-----------|-------------|-----|
| [[Node2Vec]] | No (homogeneous only) | Random walk ignores edge types |
| [[GCN]] | No | Single adjacency matrix |
| **[[R-GCN]]** | **Yes** | Separate weight matrix per relation type |
| **[[GAT]]** | **Partially** | Attention can weight by edge type |
| Metapath2Vec | Yes | Meta-path-guided random walks |

---

## In KnowledgeForge

All KnowledgeForge schemas are heterogeneous by design. The YAML schema defines:
```yaml
nodes:
  - entity: Property
  - entity: Agent
edges:
  - type: LISTED_BY   # ← explicit type = heterogeneous
  - type: SOLD_FOR
```

[[R-GCN]] is the GNN of choice for typed edge handling.

---

## Links
[[Knowledge Graph]] · [[Triple (S-P-O)]] · [[R-GCN]] · [[Link Prediction]] · [[Emergent Knowledge]] · [[KF - Architecture Overview]]

**Papers:** [[Schlichtkrull 2018 - R-GCN]] · [[Battaglia 2018 - Graph Networks]]
