---
type: concept
status: active
source_ids:
  - SRC-KGSWC2024
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: [CQ, Requirements-Driven Ontology Design]
tags:
  - concept
  - ontology
  - design
---
# Competency Questions

**Competency Questions (CQs)** are natural language questions that a knowledge graph must be able to answer. They are the requirements specification for ontology design — you design the schema to serve the questions, not the other way around.

The principle: **design ontologies from questions, not entities.**

---

## Why Start With Questions

The instinct is to model the domain ("what are the things?"). This leads to entity-centric schemas that can't answer the questions users actually ask.

CQs reverse this:
1. Ask domain experts what questions the KG must answer
2. Use those questions to drive what nodes, edges, and properties you need
3. Stop adding schema when all CQs can be answered — **just-enough semantics**

---

## CQ Process

**Step 1: Elicit 10-20 questions from domain experts**

For a property market KG:
- *Which agents listed properties below guide price?*
- *What is the 3-year price trend for a given suburb?*
- *Which properties in the same street sold within 6 months?*
- *Which agents have the highest guide-to-sale variance?*

**Step 2: Map each CQ to graph elements**

| CQ | Nodes needed | Edges needed |
|----|--------------|--------------|
| Agent underquoting | Agent, Property, Sale | LISTED, SOLD_FOR |
| Price trend | Property, Suburb, Sale | IN_SUBURB, SOLD_FOR |
| Street comparables | Property, Street | ON_STREET |

**Step 3: Verify the schema answers every CQ**

Write the Cypher/SPARQL for each CQ. If you can't, your schema is missing something.

---

## LLMs and Competency Questions

KGSWC 2024 finding: LLMs perform 20-30× better at ontology alignment tasks when ontology modules are defined using CQs rather than pure OWL axioms. The CQ framing makes the schema legible to language models.

This is the bridge between structured KGs and [[GraphRAG]] — LLMs understand CQ-based schemas and can generate correct queries against them.

---

## In KnowledgeForge

KF's YAML schemas are implicitly CQ-driven — the `nodes` and `edges` config defines exactly what the system can traverse. The `kf query` CLI command maps directly to CQ execution.

See: [[Ontology Design Patterns]] · [[GraphRAG]] · [[KF - Architecture Overview]]

---

## Links

[[Ontology Design Patterns]] · [[GraphRAG]] · [[Organising Principles]] · [[Knowledge Graph]]

**Books:** [[Knowledge Graphs and Semantic Technologies]] · [[Knowledge Graphs and LLMs in Action]]
