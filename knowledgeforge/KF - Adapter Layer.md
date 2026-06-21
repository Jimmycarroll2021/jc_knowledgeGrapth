---
type: knowledgeforge
status: active
source_ids:
  - SRC-009
  - SRC-011
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - knowledgeforge
---
# KnowledgeForge — Adapter Layer

The ingestion layer converts any structured data into [[Triple (S-P-O)|triples]]. Domain-agnostic design: new domain = new YAML schema, no engine code changes.

---

## EntityAdapter ABC

```python
class EntityAdapter(ABC):
    def __init__(self, schema: DomainSchema):
        self.schema = schema
    
    @abstractmethod
    def to_triples(self) -> list[Triple]:
        """Extract triples from the data source."""
        ...
```

---

## Concrete Adapters

| Adapter | Input | Use case |
|---------|-------|---------|
| `DictAdapter` | Python dict/list | In-memory data, testing |
| `CSVAdapter` | CSV file path | Flat files, enrichment data |
| `SQLAdapter` | SQLAlchemy session | Any SQL database |
| `PropertPeekAdapter` (future) | PP SQLAlchemy session | PropertyPeek integration |

---

## Schema-Driven Extraction

No hardcoded domain knowledge. The YAML schema drives everything:

```yaml
domain: movies
nodes:
  - entity: Movie
    id_template: "movie:{title}_{year}"
    attributes: [title, year, genre, rating]
edges:
  - type: DIRECTED_BY
    from_entity: Movie
    from_field: director
    to_entity: Person
    to_field: name
```

The adapter reads this schema, iterates the data, generates triples:
```python
Triple(
    subject_id="movie:The_Shawshank_Redemption_1994",
    subject_type="Movie",
    predicate="DIRECTED_BY",
    object_id="person:Frank_Darabont",
    object_type="Person"
)
```

---

## Science Grounding

The schema-driven approach directly implements the **KG-Hub ETL pattern** (from the paper that proved heterogeneous data fusion produces [[Emergent Knowledge]]).

The `id_template` field is the entity resolution mechanism — equivalent to canonical entity IDs in [[Knowledge Graph]] systems.

---

## Adding a New Domain (Zero Code)

1. Write `schemas/new_domain.yaml`
2. Register data source (dict, CSV, or SQL session)
3. Run `forge.ingest(adapter)` — done

The engine never needs to know what domain it's operating on.

---

## Links
[[KF - Triple Primitive]] · [[KF - Architecture Overview]] · [[Triple (S-P-O)]] · [[Heterogeneous Information Network]] · [[Emergent Knowledge]]
