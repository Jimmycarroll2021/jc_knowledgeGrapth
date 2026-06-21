---
type: book
status: active
source_ids:
  - SRC-011
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases:
  - Building Knowledge Graphs - Barrasa & Webber
tags:
  - book
---
# Building Knowledge Graphs: A Practitioner's Guide

**Authors:** Jesús Barrasa, Jim Webber
**Publisher:** O'Reilly Media / Neo4j
**Year:** 2023 (First Edition, June 2023)
**File:** `papers/Building Knowledge Graphs A Practitioner's Guide-by Jesús Barrasa, Jim Webber.md`

---

## What This Book Is

The definitive practitioner guide to building knowledge graphs in production. Written by Neo4j's chief scientist and a VP, it covers:
- Theoretical foundations
- Practical Neo4j/Cypher implementation
- LLM integration
- Enterprise deployment patterns

---

## Why a KG Is Not Just a Graph DB

> "A knowledge graph is a purposeful arrangement of data such that information is put in context and insight is readily available."

Key distinction: a graph database stores relationships. A **knowledge graph** adds **semantics** — relationships mean something specific.

A `FRAUD_RING` edge is not the same as a `WORKS_FOR` edge, even though both connect two Person nodes.

---

## Core Design Principles from the Book

1. **Ontology-first**: define your schema semantically before loading data
2. **Context is everything**: a sale price means nothing without agent, suburb, date context
3. **No schema, no insight**: unconstrained graphs produce noise, not knowledge
4. **Cross-domain reuse**: the same graph layer should serve multiple applications without modification

---

## The Knowledge Graph Advantage

> "Data that might have originally existed to serve a fraud-detection use case can be repurposed seamlessly within the knowledge graph to provide data for recommending financial products."

This is [[Emergent Knowledge]] in practice. One graph → infinite applications.

---

## LLM + Knowledge Graph Integration

The book's contemporary section covers:
- KGs provide **high-quality features** for ML models
- KGs tame **LLM hallucination** (ground-truth anchoring)
- KGs are **enriched by AI** (NLP entity extraction, relation mining)
- GraphRAG: retrieve from KG rather than pure vector search

---

## Neo4j-Specific Patterns

- **Cypher** query language for graph traversal
- **APOC** library for data loading
- **Graph Data Science** (GDS) plugin for [[Node2Vec]], link prediction, community detection
- **neosemantics** (n10s) for RDF/OWL import

---

## Relevance to KnowledgeForge

Everything in this book is directly applicable:
- Neo4j is the graph store of choice in [[KF - Architecture Overview]]
- Cypher powers the [[KF - Query API]]
- GDS provides [[Node2Vec]] in [[KF - Embedding Pipeline]]
- The ontology-first principle = our YAML schema design in [[KF - Adapter Layer]]

---

## Key Chapters

1. Introduction to Knowledge Graphs
2. Modelling Data as a Graph
3. Importing Data
4. Querying with Cypher
5. Graph Algorithms and Analytics
6. Building a Knowledge Graph Application
7. Knowledge Graphs and AI

---

## Links
[[Knowledge Graph]] · [[Triple (S-P-O)]] · [[Heterogeneous Information Network]] · [[Emergent Knowledge]] · [[Node Embedding]] · [[Link Prediction]] · [[KF - Architecture Overview]] · [[KF - Query API]] · [[KF - Embedding Pipeline]]
