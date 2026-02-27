# Governance KG (Neo4j): From HF Model/Dataset Cards to End-to-End Traceability

This repository builds an **end-to-end governance knowledge graph (KG)** for AI systems using **Neo4j**.

It ingests **Hugging Face-style Model Cards and Dataset Cards**, produces a fixed **middle JSON** format, imports it into Neo4j, and exports a **visualization graph**.  
Unlike lineage-only solutions, it treats governance narratives as **first-class, queryable objects**, including:

- **Motivation**
- **Intended Use**
- **Out-of-Scope**
- **Caveats** (bias/risks/limitations)
- **Recommendations**
- **License constraints**

This enables traceability, impact analysis, and accountability across the AI lifecycle.

---

## Project goals

### MVP (Phase 1)
- Parse HF-style **model card** and **dataset card** markdown into structured sections.
- Extract **versioned assets** (ModelVersion, DatasetVersion) and lifecycle **activities** (Preprocess, TrainRun, EvalRun).
- Convert narrative content into **Claim nodes** and anchor claims to **CardSection**.
- Emit a fixed **middle JSON** graph format (`nodes[]`, `edges[]`).
- Import into Neo4j using `MERGE` (id-based) and create an interactive HTML visualization.

### Phase 2+
- Slice-first data modeling for fine-grained change localization (`DataSlice`).
- Claim verification via `Check/TestSuite/CheckResult`.
- Release packaging with `ReleaseBundle`, governance decisions/approvals, and action triggers.
- Access tiers/policies for confidentiality-aware provenance sharing.

---

## Repository structure (high level)

- `data/cards/`  
  Input HF-style model cards and dataset cards (markdown).
- `configs/schema/`  
  Middle JSON schema + HF mapping spec.
- `configs/neo4j/`  
  Neo4j constraints and (optional) reset scripts.
- `outputs/middle_json/`  
  Generated middle JSON files.
- `outputs/graphs/`  
  Exported visualization artifacts (HTML/GraphML/Cypher).
- `src/governance_kg/`  
  Core library: parsing, extraction, Neo4j import, visualization.
- `docs/`  
  Design notes (KG schema, mapping rationale, demo queries).

---

## Setup

### Requirements
- Python >= 3.10
- Neo4j (Desktop or Docker)

### Install dependencies
If you're using `pyproject.toml`:

```bash
pip install -e .
```

> If you prefer uv/poetry, use your usual workflow (the codebase is standard Python packaging).

### Neo4j
Create a Neo4j DB and note your Bolt URI (typically `bolt://localhost:7687`).  
Copy `.env.example` to `.env` and fill in credentials:

```bash
cp .env.example .env
# then edit .env
```

(Optional) Apply constraints in Neo4j Browser:

- `configs/neo4j/constraints.cypher`

---

## Running (planned CLI)

The CLI will support:
- `extract`: cards → middle JSON
- `build-kg`: middle JSON → Neo4j
- `viz`: middle JSON → HTML graph
- `run-all`: end-to-end pipeline using `configs/pipeline.yaml`

Target UX:

```bash
python -m governance_kg.cli extract \
  --model-card data/cards/model_cards/kronos_model_card.md \
  --dataset-card data/cards/dataset_cards/dataset_card_template.md \
  --out outputs/middle_json/kronos_min_e2e_kg.json

python -m governance_kg.cli build-kg --json-path outputs/middle_json/kronos_min_e2e_kg.json

python -m governance_kg.cli viz \
  --json-path outputs/middle_json/kronos_min_e2e_kg.json \
  --out outputs/graphs/kronos_kg.html
```

---

## Design

See `docs/design.md` for:
- Node/edge types (MRM3-style metadata layer + minimal provenance backbone)
- Governance narrative layer (`Claim` nodes)
- Applicability envelopes, checks, release bundles, decisions, and actions

---

## KRONOS demo

This repo includes a demo model card under:

- `data/cards/model_cards/kronos_model_card.md`

It is used as the first end-to-end example to validate:

**cards → middle JSON → Neo4j import → visualization**

---

## Contributing

- Keep `src/` **model-agnostic** (no KRONOS-specific logic).
- Add new models/datasets by dropping cards into `data/cards/` and running the pipeline.

---

## License

See `LICENSE`.
