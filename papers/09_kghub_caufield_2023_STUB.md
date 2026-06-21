# KG-Hub — Building and Exchanging Biological Knowledge Graphs

**Authors:** J. Harry Caufield, Harshad Hegde, Vincent Emonet, et al.
**Year:** 2023
**Journal:** Bioinformatics, Volume 39, Issue 7
**DOI:** https://doi.org/10.1093/bioinformatics/btad418
**Full text:** https://academic.oup.com/bioinformatics/article/39/7/btad418/7211646 (paywall)
**PubMed:** https://pubmed.ncbi.nlm.nih.gov/37369033/

## Abstract

Knowledge graphs are a powerful approach for integrating heterogeneous data and making inferences in biology and many other domains. KG-Hub is a platform that enables standardized construction, exchange, and reuse of KGs, featuring a simple, modular extract–transform–load (ETL) pattern for producing graphs compliant with Biolink Model, a high-level data model for standardizing biological data.

KG-Hub uses ETL tooling to create new, **emergent knowledge** that is not present in any one data source; when combined, data can provide new knowledge such as indirect relationships between patient phenotypes and drugs.

## Why This Paper Matters for KnowledgeForge

- **Direct proof of concept**: heterogeneous data → fused graph → emergent knowledge
- Validates the domain-agnostic ETL adapter pattern (our `adapters/` layer)
- Shows that schema-on-read + Biolink Model ontology = reusable graph structure across domains
- KG-Hub's modular ETL maps directly to our `EntityAdapter` ABC design

## Key Quotes

> "When combined, data can provide new knowledge such as indirect relationships between patient phenotypes and drugs that is not present in any one data source."

> "KG-Hub provides a simple, modular extract–transform–load pattern for producing graphs... supporting easy exchange and reuse."

## Citation

```
Caufield JH, Hegde H, Emonet V, et al.
KG-Hub—building and exchanging biological knowledge graphs.
Bioinformatics. 2023;39(7):btad418.
doi: 10.1093/bioinformatics/btad418
```
