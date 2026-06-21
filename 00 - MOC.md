---
type: moc
status: active
source_ids:
  - SRC-001
  - SRC-011
  - SRC-012
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - moc
---
# KnowledgeForge — Map of Content

The master index. Every node in this vault connects here.

---

## Core Concepts
- [[Knowledge Graph]] — what we're building
- [[Graph Neural Network]] — how machines learn on graphs
- [[Triple (S-P-O)]] — the universal primitive
- [[Node Embedding]] — vectors that capture graph structure
- [[Message Passing]] — how information flows through the graph
- [[Link Prediction]] — discovering missing edges
- [[Inductive Learning]] — works on unseen nodes
- [[Transductive Learning]] — fixed graph only
- [[Relational Inductive Bias]] — why graphs are the right structure
- [[Combinatorial Generalization]] — infinite use of finite means
- [[Attention Mechanism]] — learning which neighbours matter
- [[Random Walk]] — sampling graph neighbourhoods
- [[Heterogeneous Information Network]] — multiple node/edge types
- [[Emergent Knowledge]] — what appears when data fuses

---

## Algorithms
- [[TransE]] — h + r ≈ t, the translation embedding
- [[GCN]] — spectral graph convolutions
- [[GraphSAGE]] — inductive neighbourhood aggregation
- [[GAT]] — attention-weighted graph convolution
- [[Node2Vec]] — biased random walk embeddings
- [[R-GCN]] — relational GCN for typed edges

---

## Papers
- [[Battaglia 2018 - Graph Networks]] ⭐ DeepMind foundation
- [[Bordes 2013 - TransE]] — KG embedding foundation
- [[Kipf 2016 - GCN]] — spectral convolutions
- [[Hamilton 2017 - GraphSAGE]] — inductive learning
- [[Velickovic 2018 - GAT]] — attention on graphs
- [[Grover 2016 - Node2Vec]] — structural embeddings
- [[Schlichtkrull 2018 - R-GCN]] — relational GCN
- [[Wu 2019 - GNN Survey]] — definitive taxonomy
- [[Jumper 2021 - AlphaFold2]] ⭐ north star application

---

## Books
- [[Building Knowledge Graphs - Barrasa & Webber]] — Neo4j practitioner guide
- [[Knowledge Graphs and LLMs in Action]]
- [[Knowledge Graphs and Semantic Technologies]]

---

## People
- [[Peter Battaglia]] — DeepMind, Graph Networks
- [[Thomas Kipf]] — GCN, R-GCN
- [[William Hamilton]] — GraphSAGE, Stanford
- [[Petar Velickovic]] — GAT, DeepMind
- [[Jure Leskovec]] — Stanford, node2vec, GraphSAGE

---

## KnowledgeForge Engine
- [[KF - Architecture Overview]]
- [[KF - Triple Primitive]]
- [[KF - Adapter Layer]]
- [[KF - Embedding Pipeline]]
- [[KF - Inference Engine]]
- [[KF - Query API]]

---

## Vault Operations
- [[Operations]] â€” dashboard for the new vault workflow
- [[Vault Operations Map]] â€” intake, manifests, logs, scripts
- [[Ingest Playbook]] â€” how new sources get compiled into notes
- [[Ingest Log]] â€” chronological writeback history
- [[Note Schema]] â€” frontmatter and provenance contract

---

## Tags
`#concept` `#algorithm` `#paper` `#book` `#person` `#knowledgeforge`
