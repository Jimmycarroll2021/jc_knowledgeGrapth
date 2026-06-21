---
type: concept
status: active
source_ids:
  - SRC-KGSWC2024
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: [Shapes Constraint Language]
tags:
  - concept
  - validation
---
# SHACL

**SHACL** (Shapes Constraint Language) is a W3C standard for validating RDF graphs against a set of shape constraints. In a knowledge graph context, SHACL shapes act as runtime contracts: they define what valid data looks like and reject or flag violations at ingest time.

---

## Why SHACL Matters

A KG without constraints grows into an inconsistent mess over time. SHACL enforces:
- Required properties (cardinality constraints)
- Value type constraints (this edge must point to a Person node)
- Access control — shapes can double as permission boundaries
- Data quality SLAs before data ever hits the graph

---

## SHACL vs Reification for Temporal Data

Both SHACL and reification are used to add metadata to triples. SHACL wins for temporal data:

| Approach | Query speed | Storage overhead | Complexity |
|----------|-------------|-----------------|------------|
| Reification | Slow (extra nodes) | High | High |
| Named Graphs | Fast (native) | Low | Medium |
| SHACL + constraints | **8× faster** | None | Low |

SHACL enforces temporal validity at write time — no runtime traversal overhead.

---

## Shape Example

```turtle
:PersonShape a sh:NodeShape ;
    sh:targetClass :Person ;
    sh:property [
        sh:path :name ;
        sh:minCount 1 ;
        sh:datatype xsd:string ;
    ] ;
    sh:property [
        sh:path :born ;
        sh:maxCount 1 ;
        sh:datatype xsd:date ;
    ] .
```

---

## In KnowledgeForge

KF uses YAML domain schemas (`DomainSchema`) as the equivalent of SHACL shapes — they enforce node/edge structure at adapter level before any triple reaches Neo4j. The pattern is: **fail fast on schema violation, not at query time.**

See: [[KF - Architecture Overview]] · [[Organising Principles]]

---

## Links

[[Named Graphs]] · [[Provenance]] · [[Organising Principles]] · [[Ontology Design Patterns]]

**Books:** [[Knowledge Graphs and Semantic Technologies]]
