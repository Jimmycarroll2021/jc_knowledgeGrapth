---
type: concept
status: active
source_ids:
  - SRC-KGSWC2024
  - SRC-BARRASA2023
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: [Graph Retrieval-Augmented Generation, KG-grounded LLM]
tags:
  - concept
  - llm
  - retrieval
---
# GraphRAG

**GraphRAG** is a retrieval-augmented generation pattern that uses a knowledge graph as the grounding layer for LLM responses. Instead of retrieving document chunks (standard RAG), GraphRAG retrieves a structured subgraph, serialises it as facts, and injects those facts into the LLM prompt.

Result: the LLM reasons over verified, structured knowledge — not raw text. Hallucinations drop sharply.

---

## Why GraphRAG Beats Naive RAG

| Approach | Context quality | Hallucination risk | Reasoning depth |
|----------|-----------------|-------------------|-----------------|
| No context | None | High | Shallow |
| Text chunk RAG | Fuzzy, verbose | Medium | Shallow |
| **GraphRAG** | Precise, structured | **Low** | **Deep** |

KGSWC 2024 finding: Chain-of-thought + KG injection reduces hallucination from F1=0.77 to F1=0.94 on factual QA benchmarks.

The key difference: a graph retrieves *relationships* not *documents*. "Morgan Freeman acted in Shawshank, directed by Darabont" is a structured fact, not a fuzzy text match.

---

## The GraphRAG Flow

```
Question: "What films did Morgan Freeman act in that were directed by Darabont?"

1. Identify anchor entities: [person:morgan_freeman]
2. Pull k-hop subgraph (k=2) from Neo4j
3. Serialise as facts:
   - (person:morgan_freeman)-[ACTED_IN]->(movie:shawshank_1994)
   - (movie:shawshank_1994)-[DIRECTED_BY]->(person:frank_darabont)
   - (person:morgan_freeman)-[ACTED_IN]->(movie:green_mile_1999)
   - (movie:green_mile_1999)-[DIRECTED_BY]->(person:frank_darabont)
4. Inject into prompt:
   "Given these verified facts: [facts]\nAnswer: {question}"
5. LLM returns: "The Shawshank Redemption and The Green Mile"
   with no hallucination because both facts are in the graph.
```

---

## Subgraph Extraction Strategies

- **k-hop neighbourhood** — all nodes within k edges of anchors (simple, works well for k≤3)
- **Shortest path** — connect pairs of anchor entities; retrieve the path
- **Topic-guided** — score edges by semantic similarity to the question; prune low-scoring edges
- **Community** — extract the entire Louvain community the anchor belongs to

---

## Prompt Engineering for GraphRAG

Effective GraphRAG prompts have 3 sections:
1. **System**: "You are a knowledge graph assistant. Answer only from provided facts."
2. **Context**: Serialised triples as human-readable bullet points
3. **Question**: The user's question + "If the facts don't support an answer, say so."

The "say so" instruction is critical — it prevents the LLM from supplementing graph facts with trained knowledge, which reintroduces hallucination.

---

## In KnowledgeForge

`knowledgeforge/llm/graphrag.py` implements this pattern. Call via:
```python
result = forge.ask_sync(
    "What properties did Agent X list below guide price?",
    anchor_ids=["agent:x"],
    hops=2,
)
print(result["answer"])   # LLM response grounded in graph facts
print(result["evidence"]) # triples used as context
```

See: [[KF - LLM Integration]] · [[Knowledge Graph]]

---

## Links

[[Entity Resolution]] · [[Provenance]] · [[Knowledge Graph]] · [[Node Embedding]] · [[Competency Questions]]

**Books:** [[Building Knowledge Graphs - Barrasa & Webber]] · [[Knowledge Graphs and LLMs in Action]]
