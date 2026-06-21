---
type: concept
status: active
source_ids:
  - SRC-002
  - SRC-011
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - concept
---
# Triple (Subject → Predicate → Object)

The **universal primitive** of knowledge representation. Everything reduces to:

```
Subject --[Predicate]--> Object
```

Also called: RDF triple, fact, assertion, (head, relation, tail).

---

## Examples

```
(Baryshnikov)  --[educated_at]-->  (Vaganova Academy)
(Vaganova Academy) --[located_in]-> (Russia)
(Property_123) --[listed_by]-->    (Agent_Smith)
(Drug_X)       --[treats]-->       (COVID-19)
```

---

## Mathematical Basis: TransE

[[TransE]] (Bordes 2013) proved triples can be embedded in vector space:

```
h + r ≈ t
```

Where h = head embedding, r = relation vector, t = tail embedding.

**Key insight:** Relationships are *translations* in embedding space.
- Paris - France + Italy ≈ Rome
- Drug_X - treats + COVID-19 ≈ predicted target

This is why the Triple is the right primitive — it's algebraically grounded.

---

## Why Not Just Tables?

A table row `(property_id, agent_name, price)` is implicitly a triple:
`(property) --[listed_by]--> (agent)` + `(property) --[asking_price]--> (price)`

But tables can't:
- Express multi-hop paths natively
- Infer missing relationships
- Compute structural similarity between entities

Triples can do all three. See [[Knowledge Graph]], [[Link Prediction]].

---

## RDF Standard

W3C standard: **Resource Description Framework**
- Subject = URI
- Predicate = URI (from an ontology)
- Object = URI or literal value

SPARQL = query language for RDF triple stores.

Neo4j uses **Property Graph Model** (nodes + typed edges) which is equivalent but more practical.

---

## In KnowledgeForge

The `Triple` dataclass is the core data structure passed between all layers:

```python
Triple(
    subject_id="property:123",
    subject_type="Property",
    predicate="LISTED_BY",
    object_id="agent:smith",
    object_type="Agent",
    weight=1.0,
    confidence=1.0,
    inferred=False
)
```

See: [[KF - Triple Primitive]]

---

## Links
[[Knowledge Graph]] · [[TransE]] · [[Node Embedding]] · [[KF - Triple Primitive]] · [[R-GCN]]

**Papers:** [[Bordes 2013 - TransE]] · [[Schlichtkrull 2018 - R-GCN]]
