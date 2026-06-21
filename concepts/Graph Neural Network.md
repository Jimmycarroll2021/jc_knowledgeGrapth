---
type: concept
status: active
source_ids:
  - SRC-001
  - SRC-008
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Graph Neural Network (GNN)

A **Graph Neural Network** is a neural network that operates directly on graph-structured data, learning representations of nodes, edges, or entire graphs by aggregating information from neighbourhoods.

---

## The Core Idea: Message Passing

See: [[Message Passing]]

Each node sends "messages" to its neighbours. Each node aggregates incoming messages and updates its own representation. Repeat for L layers → each node knows about its L-hop neighbourhood.

```
h_v^(l+1) = UPDATE( h_v^(l), AGGREGATE({ h_u^(l) : u ∈ N(v) }) )
```

After L layers, node v's representation encodes the structure L hops away.

---

## GNN Taxonomy (Wu et al. 2019)

From [[Wu 2019 - GNN Survey]]:

| Family | Key Idea | Example |
|--------|----------|---------|
| **Recurrent GNN** | Iterate until convergence | Original GNN (Scarselli 2009) |
| **Convolutional GNN** | Layer-wise neighbourhood aggregation | [[GCN]], [[GraphSAGE]], [[GAT]] |
| **Graph Autoencoder** | Encode graph → decode to reconstruct | VGAE |
| **Spatial-Temporal GNN** | Graph + time series | Traffic prediction |

---

## Key Variants Used in KnowledgeForge

- [[GCN]] — spectral convolutions, semi-supervised node classification
- [[GraphSAGE]] — inductive, samples neighbourhoods
- [[GAT]] — attention-weighted aggregation
- [[R-GCN]] — relational, handles typed edges
- [[Node2Vec]] — random walk pre-training (not strictly GNN but related)

---

## Theoretical Foundation

[[Battaglia 2018 - Graph Networks]] (DeepMind) proved that all GNNs are special cases of the **Graph Network** framework:

```
Graph Network Block:
  φ^e: edge update function
  φ^v: node update function  
  φ^u: global update function
  ρ^{e→v}: edge→node aggregation
  ρ^{v→u}: node→global aggregation
  ρ^{e→u}: edge→global aggregation
```

**Why this matters:** The framework has a strong [[Relational Inductive Bias]] — it assumes the world is made of entities and relations, and learning should respect that structure.

---

## What GNNs Enable

1. **Node classification** — label nodes using neighbourhood context
2. **Link prediction** → [[Link Prediction]] — predict missing edges
3. **Graph classification** — classify entire graphs
4. **Node embeddings** → [[Node Embedding]] — dense vectors for downstream tasks
5. **Emergent discovery** → [[Emergent Knowledge]] — patterns no single query could find

---

## Inductive vs Transductive

- **Transductive** ([[GCN]], [[Node2Vec]]): train on fixed graph, can't generalise to new nodes
- **Inductive** ([[GraphSAGE]], [[GAT]]): learns aggregation functions, works on unseen nodes

For a live system (new properties, agents added daily), **inductive is required**.
See: [[Inductive Learning]], [[Transductive Learning]]

---

## Links
[[Message Passing]] · [[Node Embedding]] · [[Relational Inductive Bias]] · [[Knowledge Graph]] · [[Link Prediction]] · [[Inductive Learning]]

**Algorithms:** [[GCN]] · [[GraphSAGE]] · [[GAT]] · [[R-GCN]] · [[Node2Vec]]
**Papers:** [[Battaglia 2018 - Graph Networks]] · [[Wu 2019 - GNN Survey]]
**People:** [[Peter Battaglia]] · [[Thomas Kipf]] · [[William Hamilton]] · [[Petar Velickovic]]
