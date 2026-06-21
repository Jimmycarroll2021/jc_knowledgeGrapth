---
type: knowledgeforge
status: active
source_ids:
  - SRC-005
  - SRC-007
  - SRC-010
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - knowledgeforge
---
# KnowledgeForge — Inference Engine

The inference engine is where [[Emergent Knowledge]] appears. It runs on the populated graph and generates new triples that nobody explicitly programmed.

---

## Two Tracks

### Track A: Rule-Based (deterministic)
Fast, interpretable, domain-specific rules.

```python
class CoOccurrenceRule(InferenceRule):
    """A-[R]->C and B-[R]->C → A-[COLLABORATED_WITH]-B"""
    
class PathShortcutRule(InferenceRule):
    """A→B→C → A→C with combined confidence"""
    
class ThresholdRule(InferenceRule):
    """If weight > threshold, generate derived edge"""
```

**PropertyPeek example:**
```python
UnderquotingPatternRule(min_listings=5, threshold=0.10)
# If agent listed 5+ properties where sale > guide by >10%
# → generate (Agent)-[:UNDERQUOTING_PATTERN {evidence_count, avg_variance}]→(Agent)
```

**Science grounding:** Path inference = [[Combinatorial Generalization]] in action. Rule A→B→C implies A→C is exactly what [[Battaglia 2018 - Graph Networks]] describes as the power of relational structure.

### Track B: GNN Link Prediction (learned)
Neo4j GDS pipeline learns which edges *should* exist from the patterns in existing edges.

```cypher
CALL gds.linkPrediction.pipeline.create('kg-link-model')
CALL gds.linkPrediction.pipeline.addFeature('kg-link-model', 
  'hadamard', { nodeProperties: ['embedding'] })
CALL gds.linkPrediction.pipeline.train('kg-link-model', 
  { modelName: 'trained-model', targetRelationshipType: 'SIMILAR_TO' })
```

**Science grounding:** This implements [[R-GCN]] + [[Link Prediction]] via the GDS library.

---

## Output

All inferred triples are written back to Neo4j with:
```
{ inferred: true, confidence: 0.0-1.0, rule: "CoOccurrenceRule" }
```

Inferred edges are **first-class citizens** in the graph — queryable, traversable, visible in graph view.

---

## What Emerges

| Input data | Emergent inference |
|------------|-------------------|
| Actor × Movie × Director triples | COLLABORATED_WITH between co-stars |
| Agent × Listing × Sale triples | UNDERQUOTING_PATTERN agent signatures |
| Drug × Target × Disease triples | PREDICTED_TREATMENT for new diseases |
| Suburb × Property × Price triples | SIMILAR_MARKET suburb clusters |

---

## Links
[[Emergent Knowledge]] · [[Link Prediction]] · [[Combinatorial Generalization]] · [[R-GCN]] · [[Graph Neural Network]] · [[KF - Architecture Overview]] · [[KF - Embedding Pipeline]]
**Papers:** [[Battaglia 2018 - Graph Networks]] · [[Schlichtkrull 2018 - R-GCN]]
