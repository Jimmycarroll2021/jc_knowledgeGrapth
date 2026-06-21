---
type: design
status: active
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
tags:
  - knowledgeforge
  - design
  - llm
---
# KF - LLM Integration

KnowledgeForge implements the [[GraphRAG]] pattern via `knowledgeforge/llm/graphrag.py`. The knowledge graph serves as the grounding layer — LLM responses are anchored to verified graph facts, not trained weights.

---

## Architecture

```
forge.ask(question, anchor_ids, hops=2)
  │
  ├── 1. k-hop subgraph extraction (Neo4j)
  │      MATCH (a {id: anchor})-[*..hops]-(b) RETURN all edges
  │
  ├── 2. Serialise as structured facts
  │      "(person:morgan_freeman)-[ACTED_IN]->(movie:shawshank_1994)"
  │
  ├── 3. Build grounded prompt
  │      System: "Answer only from provided facts."
  │      Context: [serialised triples]
  │      User: [question]
  │
  ├── 4. Claude API call (claude-haiku-4-5-20251001 by default)
  │
  └── 5. Return {answer, evidence, subgraph_size}
```

---

## Usage

```python
forge = KnowledgeForge("bolt://localhost:7687")

result = forge.ask_sync(
    question="Which properties did Agent Smith list below guide price?",
    anchor_ids=["agent:smith_realty"],
    hops=2,
    model="claude-haiku-4-5-20251001",
)

print(result["answer"])        # Grounded LLM response
print(result["evidence"])      # list of dicts: {subject, predicate, object}
print(result["subgraph_size"]) # int: nodes consulted
```

---

## Implementation: `llm/graphrag.py`

```python
class GraphRAGRetriever:
    def __init__(self, client: Neo4jClient, model: str = "claude-haiku-4-5-20251001")

    async def ask(
        self,
        question: str,
        anchor_ids: list[str],
        hops: int = 2,
    ) -> dict:
        # Returns: {answer: str, evidence: list[dict], subgraph_size: int}
```

**LLM:** Anthropic Claude via `anthropic` SDK. Defaults to Haiku for speed and cost. Override with any Claude model ID.

**Prompt strategy:** Evidence injected as numbered facts. System instruction forbids the LLM from using knowledge outside the provided facts. This is the key anti-hallucination constraint.

---

## Installation

The `anthropic` package is an optional dependency:
```bash
uv sync --extra llm
```

Requires `ANTHROPIC_API_KEY` in environment.

---

## Why k-hop, not Semantic Search

For fact-grounded QA, k-hop neighbourhood retrieval is superior to vector similarity:
- Relationships are traversed structurally, not guessed by embedding proximity
- The subgraph is factually correct — every edge in it was explicitly stored
- No embedding drift — a new node added yesterday is immediately queryable

For open-ended discovery (similar entities, cluster analysis), vector search (ChromaDB) is used via `forge.similar()`.

---

## Limitations

- **Context window:** large subgraphs (hops=3+, dense graphs) can exceed Claude's context. Default hops=2 is safe for graphs up to ~10K nodes.
- **Requires ANTHROPIC_API_KEY:** set in environment before calling `ask()`
- **No streaming:** responses are returned in full. Streaming support planned.

---

## Links

[[GraphRAG]] · [[KF - Architecture Overview]] · [[KF - Embedding Pipeline]] · [[Competency Questions]]
