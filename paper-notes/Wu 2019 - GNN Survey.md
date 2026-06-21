---
type: paper-note
status: active
source_ids:
  - SRC-008
last_compiled: 2026-04-21
last_reviewed: 2026-04-21
aliases: []
tags:
  - paper
---
# Wu et al. 2019 — A Comprehensive Survey on Graph Neural Networks

**Authors:** Zonghan Wu, Shirui Pan, Feilong Chen, Guodong Long, Chengqi Zhang, Philip S. Yu
**Venue:** IEEE Transactions on Neural Networks and Learning Systems (2021)
**arXiv:** https://arxiv.org/abs/1901.00596
**File:** `papers/08_gnn_survey_wu_2019.md`

---

## One-Line Summary

The definitive taxonomy of GNN methods — four families, comprehensive applications, benchmark comparisons.

---

## The Four GNN Families

### 1. Recurrent GNNs
- Iterate message passing until node states converge
- Original GNN (Scarselli 2009), Gated Graph Neural Network
- Expensive: must run until convergence

### 2. Convolutional GNNs
**Spectral:** filters in Fourier domain
- ChebNet (Defferrard 2016), [[GCN]] (Kipf 2016)
- Requires Laplacian eigendecomposition

**Spatial:** aggregate spatial neighbours directly
- [[GraphSAGE]], [[GAT]], [[R-GCN]]
- No eigendecomposition, scales better, inductive possible

### 3. Graph Autoencoders
- Encode graph → low-dim representation → decode to reconstruct
- VGAE (variational), ARVGA (adversarial)
- Good for [[Link Prediction]] and [[Node Embedding]]

### 4. Spatial-Temporal GNNs
- Combine spatial graph structure with temporal dynamics
- Traffic prediction, action recognition, human motion

---

## Applications Surveyed

| Domain | Task | Methods |
|--------|------|---------|
| Computer Vision | Scene graph generation | [[GAT]] variants |
| NLP | Text classification, relation extraction | [[GCN]] on syntax trees |
| Drug Discovery | Molecular property prediction | [[GraphSAGE]] |
| Traffic | Speed prediction | Spatial-Temporal GNN |
| Knowledge Graphs | Link prediction, QA | [[R-GCN]], [[TransE]] |
| Recommendation | Item prediction | PinSage |

---

## Benchmark Comparison Table

Comprehensive comparison across Cora, Citeseer, Pubmed, Reddit, and protein datasets — use this as a reference when selecting GNN variant for specific KnowledgeForge tasks.

---

## How to Use This in KnowledgeForge

When adding a new inference capability:
1. Identify the task (node classification, link prediction, clustering)
2. Look up this survey for the right GNN family
3. Check benchmark results for the data size/type

---

## Links
[[Graph Neural Network]] · [[GCN]] · [[GraphSAGE]] · [[GAT]] · [[R-GCN]] · [[Node2Vec]] · [[Link Prediction]] · [[Node Embedding]] · [[Knowledge Graph]]
