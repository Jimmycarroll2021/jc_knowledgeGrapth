---
type: concept
status: active
source_ids:
  - SRC-KGSWC2024
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: [ODP, Content Ontology Design Patterns]
tags:
  - concept
  - ontology
---
# Ontology Design Patterns

**Ontology Design Patterns (ODPs)** are reusable modelling solutions for common knowledge representation problems — the design patterns (GoF) of knowledge graphs. Rather than inventing schema from scratch, you compose from a library of proven patterns.

---

## Why ODPs Matter

Bad ontology design is the biggest source of KG tech debt:
- Overly complex schemas → poor LLM alignment
- Inconsistent entity boundaries → bad inference
- Monolithic designs → impossible to extend

ODPs fix this by encoding hard-won community wisdom into composable modules.

---

## Key Pattern Categories

**Structural ODPs** — basic graph shapes:
- *N-ary Relation* — attach attributes to edges (the "reification the right way" pattern)
- *Part-Whole* — hierarchical composition
- *Participation* — event + participant modelling

**Reasoning ODPs** — enable inference:
- *Trajectory* — ordered sequence of events
- *Transition* — state machine modelling
- *Classification* — subtype hierarchies

**Anti-patterns to avoid:**
- *Everythingification* — using `owl:Thing` as a type
- *Spaghetti Ontology* — no module boundaries
- *Magic Strings* — using literals where entities belong

---

## 400+ Published Patterns

The ODP portal (ontologydesignpatterns.org) hosts 400+ peer-reviewed patterns. They solve ~80% of common KG modelling problems. Before designing a new schema element, check if an ODP already exists.

---

## Connection to Competency Questions

Good ontology design starts with [[Competency Questions]] — the questions the KG must be able to answer. Each CQ maps to one or more ODPs. This is the "requirements-driven design" approach:

1. Write 10 CQs for your domain
2. Identify which ODP satisfies each CQ
3. Compose your ontology from those ODPs

---

## In KnowledgeForge

KF's YAML schema files are lightweight ODPs — they define the modular structure for each domain without committing to OWL/RDF complexity. The `DomainSchema` class composes these modules at load time.

See: [[Competency Questions]] · [[SHACL]] · [[KF - Architecture Overview]]

---

## Links

[[Competency Questions]] · [[SHACL]] · [[Organising Principles]] · [[Knowledge Graph]]

**Books:** [[Knowledge Graphs and Semantic Technologies]] · [[Knowledge Graphs and LLMs in Action]]
