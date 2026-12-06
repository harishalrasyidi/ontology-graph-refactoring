# Ontology Graph Refactoring

An ontology-agnostic implementation and research project for RDF-to-Labeled Property Graph (LPG) transformation and query-oriented graph refactoring.

## Overview

This project explores the transformation of RDF-derived graph structures into optimized Labeled Property Graphs (LPGs) using:

- **Neosemantics (n10s):** Mapping RDF data into Neo4j.
- **Property-to-Label (P2L):** Transforming selected property values into node labels.
- **Property-to-Node (P2N):** Transforming selected property values into separate graph nodes and relationships.

The goal is to investigate how ontology-aware and query-oriented graph refactoring can support more efficient Cypher query execution.

## Project Scope

1. RDF-to-LPG mapping using Neosemantics.
2. Analysis of RDF/OWL construct representation in LPG.
3. Design of configurable P2L and P2N transformation rules.
4. Implementation and validation of graph transformations.
5. Query performance evaluation.

## Technology Stack

- Neo4j
- Neosemantics (n10s)
- Python
- Cypher
- RDF / OWL
- Turtle (.ttl)

## Repository Structure

- `docs/` — Research documentation.
- `src/` — Transformation implementation.
- `config/` — Example transformation configurations.
- `tests/` — Implementation tests.

## Research Dataset

OBC-ONTO is used as an initial case study. The implementation is designed to avoid ontology-specific hardcoding where possible.

## Project Status

Research and implementation in progress.
