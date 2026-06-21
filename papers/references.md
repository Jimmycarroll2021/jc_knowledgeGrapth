# KnowledgeForge — Grounding Papers

10 foundational papers that justify every architectural decision in this engine.

---

## 01 — Graph Networks (DeepMind, 2018)
**File:** `01_graph_networks_deepmind_2018.pdf`
**Title:** Relational Inductive Biases, Deep Learning, and Graph Networks
**Authors:** Battaglia, Hamrick, Bapst et al. (DeepMind, Google Brain, MIT)
**arxiv:** https://arxiv.org/abs/1806.01261

**What it gives us:** The theoretical WHY. Proves graphs are the correct inductive bias for relational data. Introduces the Graph Network (GN) framework — every GNN is a special case. This is the philosophical foundation of KnowledgeForge.

**Key insight:** "Combinatorial generalization — constructing new inferences, predictions, and behaviours from known building blocks" is only possible with relational structure. Tables and vectors can't do it. Graphs can.

---

## 02 — TransE (Facebook AI, 2013)
**File:** `02_transe_bordes_2013.pdf`
**Title:** Translating Embeddings for Modeling Multi-relational Data
**Authors:** Bordes, Usunier, Garcia-Duran, Weston, Yakhnenko (Facebook AI Research)
**NeurIPS:** https://proceedings.neurips.cc/paper/2013/hash/1cecc7a77928ca8133fa24680a88d2f9-Abstract.html

**What it gives us:** The mathematical basis for the Triple primitive. Proves that Subject → Predicate → Object can be embedded in vector space where **h + r ≈ t**. Every knowledge graph embedding descends from this.

**Key insight:** Relationships are *translations* in embedding space. If you know `Paris - France + Italy`, you get `Rome`. This is how our inference engine finds implicit relationships.

---

## 03 — GCN (Kipf & Welling, 2016)
**File:** `03_gcn_kipf_welling_2016.pdf`
**Title:** Semi-Supervised Classification with Graph Convolutional Networks
**Authors:** Kipf & Welling (University of Amsterdam)
**arxiv:** https://arxiv.org/abs/1609.02907

**What it gives us:** Message passing = neighbor aggregation. Each node's representation becomes a function of its neighbourhood. This is the foundation of our embedding layer — structural context is baked into every node vector.

**Key insight:** You don't need labels to learn from a graph. The graph structure itself is the supervision signal.

---

## 04 — GraphSAGE (Stanford, 2017)
**File:** `04_graphsage_hamilton_2017.pdf`
**Title:** Inductive Representation Learning on Large Graphs
**Authors:** Hamilton, Ying & Leskovec (Stanford)
**arxiv:** https://arxiv.org/abs/1706.02216

**What it gives us:** Inductive learning — the model works on nodes it has never seen before. Critical for a live system where new properties, agents, and entities are added daily. GCN is transductive (fixed graph); GraphSAGE is inductive (open world).

**Key insight:** Learn *aggregation functions*, not fixed embeddings. New node comes in → aggregate from its neighbours → instant embedding.

---

## 05 — GAT (DeepMind/Cambridge, 2018)
**File:** `05_gat_velickovic_2018.pdf`
**Title:** Graph Attention Networks
**Authors:** Veličković, Cucurull, Casanova, Romero, Liò, Bengio
**arxiv:** https://arxiv.org/abs/1710.10903

**What it gives us:** Attention weights over edges — the graph learns *which relationships matter most* without being told. A `SOLD_FOR` edge from an underquoting agent gets different weight than one from a reputable agent. Powers our weighted edge inference.

**Key insight:** Not all neighbours are equal. Attention lets the model figure out which connections carry signal.

---

## 06 — node2vec (Stanford, 2016)
**File:** `06_node2vec_grover_2016.pdf`
**Title:** node2vec: Scalable Feature Learning for Networks
**Authors:** Grover & Leskovec (Stanford)
**arxiv:** https://arxiv.org/abs/1607.00653

**What it gives us:** Biased random walk → Word2Vec embeddings. Structural similarity surfaces automatically — nodes that appear in similar contexts get similar vectors. This is exactly what Neo4j GDS Node2Vec implements and what we call in `embeddings/node2vec.py`.

**Key insight:** DFS walks = structural equivalence. BFS walks = community/homophily. The `p` and `q` parameters let you tune which you want.

---

## 07 — R-GCN (Schlichtkrull et al., 2018)
**File:** `07_rgcn_schlichtkrull_2018.pdf`
**Title:** Modeling Relational Data with Graph Convolutional Networks
**Authors:** Schlichtkrull, Kipf, Bloem, van den Berg, Titov, Welling
**arxiv:** https://arxiv.org/abs/1703.06103

**What it gives us:** Extends GCN to *typed* edges. `ACTED_IN` and `DIRECTED_BY` are different relationships — they should have different weight matrices. Required for our multi-relation schema where `LISTED_BY`, `SOLD_FOR`, `LOCATED_IN` all mean different things.

**Key insight:** Relation-specific transformation matrices. Each edge type gets its own learned projection.

---

## 08 — GNN Survey (Wu et al., 2019)
**File:** `08_gnn_survey_wu_2019.pdf`
**Title:** A Comprehensive Survey on Graph Neural Networks
**Authors:** Wu, Pan, Chen, Long, Zhang, Philip
**arxiv:** https://arxiv.org/abs/1901.00596

**What it gives us:** The definitive taxonomy: recurrent GNNs, convolutional GNNs, graph autoencoders, spatial-temporal GNNs. Use as reference when deciding which GNN variant to use in the inference layer for a specific task.

**Key insight:** Different graph tasks → different GNN families. Node classification ≠ link prediction ≠ graph classification.

---

## 09 — KG-Hub (Caufield et al., 2023)
**File:** `09_kghub_caufield_2023_STUB.md` *(paywall — stub with abstract + citation)*
**Title:** KG-Hub — Building and Exchanging Biological Knowledge Graphs
**Authors:** Caufield, Hegde, Emonet et al.
**DOI:** https://doi.org/10.1093/bioinformatics/btad418

**What it gives us:** Real-world proof that the domain-agnostic ETL pattern works. KG-Hub fuses 40+ heterogeneous biological databases into one graph, and emergent knowledge appears that no single source contained. This is exactly what KnowledgeForge aims to do generically.

**Key insight:** "When combined, data can provide new knowledge such as indirect relationships between patient phenotypes and drugs." The graph is the integration layer, not the data warehouse.

---

## 10 — AlphaFold2 (DeepMind, 2021)
**File:** `10_alphafold2_jumper_2021.pdf`
**Title:** Highly Accurate Protein Structure Prediction with AlphaFold
**Authors:** Jumper, Evans, Pritzel et al. (DeepMind)
**Nature:** https://www.nature.com/articles/s41586-021-03819-2

**What it gives us:** The north star. GNNs operating on molecular graphs (amino acid residue interactions) solved a 50-year unsolved problem in biology. This is what graph-based emergent knowledge can achieve at full power. Every design decision in KnowledgeForge should be made with this outcome in mind.

**Key insight:** The Evoformer module is essentially a GNN over a residue-pair graph with attention. It "discovered" protein folding rules by learning from the evolutionary graph of sequences — not from chemistry rules.

---

## Architectural Decisions These Papers Lock In

| Decision | Grounded By |
|----------|-------------|
| Triple as universal primitive (S→P→O) | TransE #02 |
| Typed, weighted edges | R-GCN #07 |
| Node2Vec structural embeddings | node2vec #06 + GCN #03 |
| Inductive (works on new nodes) | GraphSAGE #04 |
| Attention-weighted inference | GAT #05 |
| Domain-agnostic ETL fusion | KG-Hub #09 |
| Graphs as the right data structure | Graph Networks #01 |
| Scientific discovery is possible | AlphaFold2 #10 |
