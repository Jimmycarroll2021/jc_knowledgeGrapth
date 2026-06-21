---
type: knowledgeforge
status: active
source_ids:
  - SRC-002
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - knowledgeforge
---
# KnowledgeForge — Triple Primitive

The `Triple` dataclass is the universal unit of knowledge in KnowledgeForge. Everything reduces to triples before entering the graph store.

---

## The Dataclass

```python
@dataclass
class Triple:
    subject_id: str        # "movie:tt0111161"
    subject_type: str      # "Movie"
    predicate: str         # "DIRECTED_BY"
    object_id: str         # "person:frank_darabont"
    object_type: str       # "Person"
    weight: float = 1.0    # edge strength
    confidence: float = 1.0
    valid_from: datetime | None = None
    valid_to: datetime | None = None
    properties: dict = field(default_factory=dict)
    inferred: bool = False
```

---

## Why This Design

- `subject_type` + `object_type` → heterogeneous node labels in Neo4j
- `predicate` → typed edge label (enables [[R-GCN]] aggregation)
- `weight` → used in embedding and inference scoring
- `confidence` → learned confidence from [[Link Prediction]]
- `valid_from/to` → temporal validity windows
- `inferred: bool` → distinguishes observed vs inferred edges (crucial for trust)

---

## Mathematical Grounding

From [[TransE]]: if (h, r, t) is a valid triple, then in embedding space:
```
h + r ≈ t
```

The Triple dataclass is the discrete representation of this continuous algebraic relationship.

---

## Flow Through the Engine

```
Raw data (dict, CSV, SQL)
  ↓ EntityAdapter
list[Triple]
  ↓ GraphLoader
Neo4j nodes + edges
  ↓ Node2Vec
h_v ∈ ℝ^128 per node
  ↓ InferenceEngine
New inferred triples (inferred=True)
  ↓ QueryAPI
Results
```

---

## Links
[[Triple (S-P-O)]] · [[TransE]] · [[R-GCN]] · [[KF - Adapter Layer]] · [[KF - Architecture Overview]] · [[Heterogeneous Information Network]]
