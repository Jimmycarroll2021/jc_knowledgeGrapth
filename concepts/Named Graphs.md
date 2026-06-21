---
type: concept
status: active
source_ids:
  - SRC-KGSWC2024
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: [Quad Store, Named Graph]
tags:
  - concept
  - temporal
---
# Named Graphs

A **named graph** extends the RDF triple (S, P, O) to a quad (S, P, O, **G**), where G is the graph name (a URI or identifier). The same triple can exist in multiple named graphs simultaneously, each with different context, provenance, or temporal validity.

---

## Why Named Graphs Beat Reification

Temporal modelling requires attaching metadata (timestamps, sources, confidence) to triples. Two approaches exist:

**Reification** — creates 4 extra nodes per triple to hold metadata:
- Requires 5 triples to represent 1 fact + metadata
- Queries explode in complexity
- No native graph engine support

**Named Graphs** — the graph identifier carries the context:
- Native support in Neo4j (database per graph), Stardog, Oxigraph
- Queries stay clean: `GRAPH :2026-Q1 { ?s ?p ?o }`
- Used by Wikidata for statement-level provenance

---

## Temporal Modelling Pattern

```turtle
# Graph :snapshot-2026-01 contains facts as of January 2026
GRAPH :snapshot-2026-01 {
    :property_123 :guidePrice 850000 .
    :property_123 :suburb :braddon .
}

# Graph :snapshot-2026-04 contains updated facts
GRAPH :snapshot-2026-04 {
    :property_123 :salePrice 930000 .
    :property_123 :suburb :braddon .
}
```

Query across time: "What did we know in Jan that changed by Apr?"

---

## In KnowledgeForge

KF stores triples in Neo4j, which doesn't natively support named graphs but achieves the same with:
1. `graph_id` property on relationships — partition by snapshot/source
2. Cypher queries filtered by `graph_id`
3. Future: separate Neo4j databases per domain acting as named graph spaces

The `Triple` dataclass has `valid_from` / `valid_to` fields that serve a similar purpose to temporal named graphs.

See: [[Provenance]] · [[KF - Architecture Overview]]

---

## Links

[[SHACL]] · [[Provenance]] · [[Triple (S-P-O)]] · [[Organising Principles]]

**Books:** [[Knowledge Graphs and Semantic Technologies]]
