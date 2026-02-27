# Design: End-to-End Governance Knowledge Graph (Neo4j)

This document specifies an **end-to-end governance knowledge graph (KG)** for AI systems using Neo4j. It integrates:

* **Hugging Face-style Model Cards** and **Dataset Cards** (human-facing documentation)
* **Provenance/lineage** across the AI lifecycle (traceability + reproducibility)
* **Governance narratives** as *first-class, queryable objects* (motivation, intended use, caveats, recommendations)
* **Verification and actions** (claims become checkable; failures trigger governance actions)
* **Release bundles and diffs** (auditable packaging over time)

The design is optimized for:

1. **Traceability**: who/what/when/how artifacts were produced
2. **Impact analysis**: a data change triggers localization and identifies affected models/deployments
3. **Accountability**: who is responsible/approved what, and why
4. **Reproducibility**: bundle all required evidence and make versions comparable

---

## 1. Core principles

### 1.1 MRM3-style engineering ontology + minimal PROV-compatible backbone

We adopt an **engineering-first KG backbone** (MRM3-style) for ML metadata (model ↔ training ↔ datasets ↔ hardware ↔ evaluation). We keep provenance **PROV-compatible** at the semantic level, but do not implement full PROV-O.

Minimal provenance semantics:

* **Entities** (artifacts): datasets, dataset versions, code, models, reports
* **Activities** (processes): preprocessing, training, evaluation, release, change events
* **Agents** (actors): people, teams, service accounts, funders

### 1.2 Governance narratives are first-class (Claims)

Motivation, intended use, caveats, and recommendations are **not** stored as text blobs. They are represented as **Claim nodes** linked to:

* the artifact(s) they apply to (`ABOUT`)
* the documentation section they come from (`DOCUMENTED_IN`)
* evidence (optional) and checks (`SUPPORTED_BY`, `VERIFIED_BY`)

### 1.3 “End-to-end” means a closed loop

A governance system is not complete without:

* **Verification**: claims can be validated by checks/tests
* **Decisioning**: approvals/exceptions are recorded
* **Actions**: failures/changes trigger re-evaluation, retraining, or release blocks

### 1.4 Versioning is mandatory

Every provenance statement must ultimately connect to a **versioned artifact**:

* `DatasetVersion` and `ModelVersion` are required.
* `ReleaseBundle` is required for auditable publication.

### 1.5 Slice-first for realistic impact analysis

Impact analysis should be localized to **data slices**, not only whole datasets:

* institutions, platforms, tissues, marker sets, cohorts, time windows, etc.

---

## 2. Data model overview

We use a Neo4j **property graph** (labels + properties on nodes; typed relationships).

### 2.1 Node label taxonomy

#### A) Documentation / Evidence

* `CardDoc` — a document (Model Card or Dataset Card)
* `CardSection` — a section within a card (for anchoring and diffing)
* `ArtifactRef` — a referenced file/script/URI (e.g., `marker_metadata.csv`, GitHub repo URL)

#### B) Assets (Entities)

* `Dataset`
* `DatasetVersion` *(required)*
* `DataSlice` *(recommended; critical for localization)*
* `Model`
* `ModelVersion` *(required)*
* `CodeArtifact` *(repo+commit or container digest)*
* `Config` *(optional; can be embedded in Activity props)*
* `EvalReport`
* `MetricDefinition` *(recommended; ensures consistent metric semantics)*
* `MetricValue` *(recommended; supports slice-level performance)*
* `DeploymentArtifact` *(optional)*

#### C) Activities

* `Ingest` / `Collect`
* `Process` / `Preprocess`
* `Annotate` *(optional)*
* `Split`
* `TrainRun`
* `EvalRun`
* `Release`
* `ChangeEvent` *(for change localization)*

#### D) Agents

* `Person`
* `Org` / `Team`
* `ServiceAccount` *(optional)*
* `Funder` *(often an `Org` with additional label)*

#### E) Governance narratives (Claims)

All narrative content is represented as `Claim` nodes with sublabels:

* `MotivationClaim`
* `IntendedUseClaim`
* `OutOfScopeClaim`
* `CaveatClaim` *(bias/risks/limitations)*
* `RecommendationClaim`
* `LicenseConstraint`

#### F) Applicability / Scope (Domain-of-Validity)

* `ApplicabilityEnvelope` — a structured, queryable definition of where the model/data is valid
* `ScopeConstraint` *(optional alias)*

Typical envelope dimensions:

* modality, task, platform, tissue/cohort, marker set, preprocessing requirements, environment

#### G) Verification (checks) and policy-as-code

* `Check` — a concrete validation rule (can be a script, query, or test)
* `TestSuite` — grouped checks
* `CheckResult` — outcome of running a check on a given artifact/version

#### H) Decisions, approvals, exceptions

* `DecisionRecord` — recorded governance decision (“approved for release”, “exception granted”)
* `Approval` — explicit approval object
* `Exception` — formal exception/waiver with rationale

#### I) Release packaging

* `ReleaseBundle` — an auditable bundle linking model/data versions + documentation + provenance + checksums

#### J) Governance actions (closed loop)

* `Action` — a triggered governance action (re-evaluate, retrain, block release, request review)

#### K) Access control / confidentiality

* `AccessTier` — classification labels (public/internal/restricted)
* `Policy` — governance rule/policy referenced by assets and decisions

---

## 3. Relationship types

### 3.1 Provenance backbone (PROV-like)

* `USED` : (Activity) → (Entity)
* `GENERATED` : (Activity) → (Entity)
* `DERIVED_FROM` : (Entity) → (Entity)
* `ASSOCIATED_WITH` : (Activity) → (Agent)
* `ATTRIBUTED_TO` : (Entity) → (Agent)
* `HAS_VERSION` : (Dataset|Model) → (DatasetVersion|ModelVersion)
* `HAS_SLICE` : (DatasetVersion) → (DataSlice)

### 3.2 Documentation anchoring

* `PART_OF` : (CardSection) → (CardDoc)
* `DESCRIBED_IN` : (Entity|Activity) → (CardSection)
* `DOCUMENTED_IN` : (Claim) → (CardSection)

### 3.3 Governance narratives

* `ABOUT` : (Claim) → (Entity|Activity|DataSlice|ApplicabilityEnvelope)
* `SUPPORTED_BY` : (Claim) → (EvalReport|ArtifactRef|CodeArtifact|CheckResult)
* `CONSTRAINS` : (LicenseConstraint) → (ModelVersion|DeploymentArtifact|ReleaseBundle)

### 3.4 Applicability / scope

* `APPLIES_TO` : (ApplicabilityEnvelope) → (ModelVersion|DatasetVersion)
* `REQUIRES` : (ApplicabilityEnvelope) → (ArtifactRef|Process)
* `VIOLATES` *(optional)* : (UseCase|DatasetVersion|DataSlice) → (ApplicabilityEnvelope)

### 3.5 Verification

* `VERIFIED_BY` : (Claim) → (Check|TestSuite)
* `RUN_ON` : (CheckResult) → (DatasetVersion|ModelVersion|ReleaseBundle)
* `RESULT_OF` : (CheckResult) → (Check)
* `MEASURED_IN` : (MetricValue) → (EvalReport)
* `DEFINES` : (MetricDefinition) → (MetricValue)

### 3.6 Decisions and accountability

* `DECIDED_IN` : (DecisionRecord) → (ReleaseBundle|DeploymentArtifact)
* `APPROVED_BY` : (Approval) → (Agent)
* `APPROVES` : (Approval) → (ReleaseBundle|Exception)
* `JUSTIFIED_BY` : (DecisionRecord|Exception) → (Claim|CheckResult|EvalReport)
* `ACCOUNTABLE_FOR` : (Agent) → (Claim|ReleaseBundle|DeploymentArtifact)

### 3.7 Release bundles and diffs

* `BUNDLES` : (ReleaseBundle) → (Entity|Activity|CardDoc|ArtifactRef)
* `SUPERSEDES` : (ReleaseBundle) → (ReleaseBundle)

### 3.8 Actions (closed loop)

* `TRIGGERED_BY` : (Action) → (ChangeEvent|CheckResult)
* `AFFECTS` : (Action) → (ModelVersion|DeploymentArtifact|ReleaseBundle)
* `REQUIRES_REVIEW_BY` : (Action) → (Agent|Team)

### 3.9 Access control

* `CLASSIFIED_AS` : (Node) → (AccessTier)
* `GOVERNED_BY` : (Node) → (Policy)

---

## 4. Node properties (minimum required fields)

### 4.1 Universal properties

All nodes MUST have:

* `id` (string, globally unique)

Recommended:

* `name` (human-readable)
* `created_at` (ISO timestamp, if available)

### 4.2 Claim properties

Minimum:

* `text`
* `claim_type` (motivation | intended_use | caveat | recommendation | out_of_scope | license)
* `scope` (model | dataset | slice | activity | release)

Recommended:

* `subtype` (e.g., caveat:data_bias, intended_use:downstream)
* `severity` (low/medium/high)
* `status` (unverified/verified/contradicted)

### 4.3 ApplicabilityEnvelope properties

* `dimensions` (map of dimension → allowed values / constraints)
* `notes` (optional)

Example dimensions:

* `modality`: multiplex_spatial_proteomics
* `platform`: [CODEX, IMC]
* `marker_id_max`: 512
* `requires_normalization`: marker_specific_mean_std

### 4.4 Check / CheckResult

Check:

* `check_id`, `description`, `implementation_ref` (script/command/query)
* `severity`

CheckResult:

* `status` (pass/fail/warn)
* `details` (optional)
* `run_at`

### 4.5 ReleaseBundle

* `version`
* `bundle_hash` *(recommended)*
* `contents_manifest_ref` *(recommended)*

### 4.6 DecisionRecord / Exception

DecisionRecord:

* `decision_type` (approve_release/block_release/grant_exception)
* `rationale`
* `timestamp`

Exception:

* `scope`
* `expiry` *(optional)*
* `rationale`

---

## 5. ID conventions

Use prefixed IDs to avoid collisions:

* `doc:<name>:<type>:<version>`
* `sec:<doc>:<section_slug>`
* `model:<name>`
* `model_version:<name>:<variant_or_revision>`
* `dataset:<name>`
* `dataset_version:<name>:<version>`
* `slice:<dataset_version>:<dimension>:<value_slug>`
* `act:<type>:<name>:<version>`
* `claim:<name>:<claim_type>:<slug>`
* `env:<name>:<version>` (ApplicabilityEnvelope)
* `check:<name>:<check_id>`
* `check_result:<run>:<check_id>`
* `bundle:<name>:<version>`
* `decision:<bundle>:<timestamp>`
* `action:<type>:<timestamp>`

---

## 6. MVP pipeline outputs

### 6.1 Middle JSON (fixed format)

Backend-agnostic intermediate representation:

```json
{
  "schema_version": "0.2",
  "graph_id": "kg:<project>:<release>:<v>",
  "nodes": [
    {"id": "...", "labels": ["ModelVersion"], "props": {"name": "..."}}
  ],
  "edges": [
    {"type": "GENERATED", "source": "...", "target": "...", "props": {"note": "..."}}
  ]
}
```

### 6.2 Neo4j import

* `MERGE (n {id})` + `SET n += props` + add labels
* `MERGE (a)-[r:TYPE]->(b)` + `SET r += props`

### 6.3 Visualization

Export an HTML visualization grouping:

* **Provenance backbone** (DatasetVersion, Process, TrainRun, ModelVersion, EvalRun)
* **Governance layer** (Claims, ApplicabilityEnvelope, Checks)
* **Release layer** (ReleaseBundle, DecisionRecord, Action)

---

## 7. Canonical queries (must support)

### Q1: Traceability (data → model)

```cypher
MATCH p=(d:DatasetVersion)<-[:USED]-(:TrainRun)-[:GENERATED]->(m:ModelVersion)
RETURN p;
```

### Q2: Governance narratives for a model version

```cypher
MATCH (c:Claim)-[:ABOUT]->(m:ModelVersion)
RETURN m, collect(c) AS claims;
```

### Q3: Claim provenance (claim → section → doc)

```cypher
MATCH (c:Claim)-[:DOCUMENTED_IN]->(s:CardSection)-[:PART_OF]->(d:CardDoc)
RETURN c, s, d;
```

### Q4: Applicability envelope for a model

```cypher
MATCH (e:ApplicabilityEnvelope)-[:APPLIES_TO]->(m:ModelVersion)
RETURN m, e;
```

### Q5: Verification failures that trigger actions

```cypher
MATCH (cr:CheckResult {status:'fail'})<-[:TRIGGERED_BY]-(a:Action)
RETURN cr, a;
```

### Q6: Release diff chain

```cypher
MATCH p=(b2:ReleaseBundle)-[:SUPERSEDES*]->(b1:ReleaseBundle)
RETURN p;
```

---

## 8. Neo4j constraints (recommended)

```cypher
CREATE CONSTRAINT node_id_unique IF NOT EXISTS
FOR (n) REQUIRE n.id IS UNIQUE;
```

---

## 9. Mapping guidance (HF templates)

### Model Card

* Summary / Model description → `MotivationClaim`, `DESCRIBED_IN` facts
* Uses → `IntendedUseClaim`, `OutOfScopeClaim`, `ApplicabilityEnvelope` (if structured)
* Bias/Risks/Limitations → `CaveatClaim`
* Recommendations → `RecommendationClaim`
* License → `LicenseConstraint` + `CONSTRAINS`
* Training/Eval → `DatasetVersion`, `DataSlice`, `TrainRun`, `EvalRun`, `EvalReport`, `MetricValue`

### Dataset Card

* Curation Rationale → `MotivationClaim` (scope=dataset)
* Uses/out-of-scope → claims (scope=dataset)
* Sensitive info → caveat/privacy claim
* Bias/risks/limitations → caveat claims
* Recommendations → recommendation claims
* Creation/processing → `Ingest/Process` activities + `USED/GENERATED`

---

## 10. Notes on scope

This design is intentionally modular:

* You can start with **MRM3 metadata layer + Claims + minimal provenance backbone**.
* Then progressively add **ApplicabilityEnvelope**, **Checks**, **ReleaseBundle**, **Decisions**, and **Actions**.

End-to-end governance is achieved when:

1. cards are parseable into structured claims,
2. claims attach to versions and slices,
3. checks validate claims and produce results,
4. releases bundle evidence and record decisions,
5. changes/failures trigger actions.
