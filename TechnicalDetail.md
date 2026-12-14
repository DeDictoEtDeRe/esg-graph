# ESG Adaptive Graph — Technical Detail

Companion document to `Specification.md`. `Specification.md` defines **what** the ESG adaptive-graph knowledge website must do; this document proposes **how to build it**, using Django for the backend and TypeScript for the frontend. It is a proposal with recommended defaults and alternatives, intended for the developer.

## 1. Stack recommendation

| Layer | Recommendation | Alternative |
| --- | --- | --- |
| Backend | Django 5 + DRF (Django REST Framework) | FastAPI (if you need higher concurrency or async PDF streaming) |
| Database (graph) | PostgreSQL + Apache AGE, or Neo4j | Postgres GraphQL via Hasura |
| Database (relational) | PostgreSQL | — |
| Cache | Redis | — |
| Search | PostgreSQL full-text + Elasticsearch for regulatory corpus | Postgres only for v1 |
| Frontend | React + TypeScript + Vite | Svelte + TypeScript if you want less boilerplate |
| Graph rendering | Cytoscape.js or Sigma.js (large graphs >5k nodes) | D3-force, or React Flow (lighter, more node-centric) |
| State / data fetching | React Query (TanStack Query) + Zustand | Redux Toolkit |
| Charts / dashboards | ECharts | Recharts |
| PDF export backend | Playwright headless Chromium (HTML → PDF) | WeasyPrint (print-friendly CSS) |
| Task queue | Celery + Redis | — |
| Container | Docker + docker-compose (postgres, neo4j/AGE, redis, backend, frontend, worker) | — |
| CI | GitHub Actions: lint (ruff, mypy, eslint, tsc), tests, build | — |

## 2. Backend architecture (Django)

Suggested app layout under `apps/`:

- `knowledge` – core knowledge-graph entities (terms, requirements, standards, ISOs, formats, etc.), relationship table, versioning.
- `regulatory` – adaptive regulatory engine (filter by jurisdiction, org type, industry, size, period, framework).
- `carbon` – carbon calculation engine (activity data, emission factors, GWP, scope aggregation).
- `orgs` – organization profiles, jurisdiction applicability, reporting period.
- `reports` – report assembly, disclosure package, ESEF/XBRL/JSON-LD/CSV export, PDF export.
- `ai` – agent endpoints (explain, compare, gap detection, outdated standards), backed by an LLM call layer with structured JSON output.
- `audit` – evidence ledger, conflicts, blocked sources, generation metadata.

Key patterns:

- **Single `Relationship` table** (source node id, target node id, type, valid_from, valid_to, source_ref) instead of per-type edges. This is much easier to query, filter, and keep historically traceable, matching the Specification rule that "superseded and conflicting sources remain traceable."
- **Contextual classification**: `Requirement.classification` is stored as `MANDATORY | RECOMMENDED | VOLUNTARY | NOT_APPLICABLE` **per (jurisdiction, org_type, reporting_period)** triple, never as a fixed column on the term. Model it as a separate `Obligation_Context` table.
- **JSONB payload** on each node for standard-specific fields (e.g., ISO version, a standard's issuing body, a format's MIME family) without schema churn.
- **Versioned snapshots** of the knowledge graph per reporting period. When a new period opens, clone the active state and freeze the old one. This is what makes PDF/XBRL exports reproducible.

## 3. Data model (core entities)

Aligns with the Specification's data architecture:

```text
ESG_Term, ESG_Pillar, Requirement, Recommendation,
Regulation, Standard, ISO_Standard, Framework,
Emission_Category, GHG_Scope, Emission_Factor,
Organization, Jurisdiction, Reporting_Period,
Evidence, Relationship, Disclosure_Format
```

Add two auxiliary entities:

- `Obligation_Context` – (requirement_id, jurisdiction, org_type, industry, period, classification, deadline, assurance_required, source_url).
- `Graph_Version` – a frozen snapshot of the knowledge graph used for a specific report. Every PDF/XBRL export references a `graph_version_id`.

## 4. Carbon calculation engine

- `Emission_Factor` table: id, gas, unit, EF value, source, geographic applicability, reference year, methodology.
- `Activity_Data` table: id, organization_id, period, emission_category_id, scope, activity value, unit, source.
- Service layer:
  - `compute_total(activity_data_ids, gwp_year)` → returns CO2e per category, per scope, and grand total.
  - `compute_by_scope(activity_data_ids)` → scope 1/2/3 roll-up.
  - Every calculation writes a `Calculation_Record` preserving inputs, EFs, GWP set, and result. This satisfies the Specification rule "preserve its input data and methodology."
- Refuse incompatible units: type-check EF unit against activity unit and raise `UnitMismatchError` instead of silently converting.

## 5. Disclosure and PDF export pipeline

Recommended order inside `apps/reports`:

1. **Assemble context**: org + period + framework + jurisdiction.
2. **Run regulatory engine** → mandatory/relevant obligations.
3. **Run carbon engine** → emissions tables.
4. **Assemble disclosure document** as an intermediate HTML (or Jinja2 template) with:
   - Human-readable narrative.
   - Structured data tables (GRI, SASB, CDSB content codes, EU Taxonomy alignment).
   - Embedded evidence citations.
5. **Emit machine-readable artifacts** from the same intermediate:
   - ESEF / iXBRL (XHTML + XBRL tags) for EU CSRD.
   - XBRL for SEC.
   - JSON-LD for graph exchange.
   - CSV/Excel for data tables.
6. **Render PDF** from the HTML using Playwright (or WeasyPrint for print-friendly CSS). The PDF gets a "Generated" metadata block: jurisdiction, org, period, graph_version_id, generation timestamp, data cutoff, standards used.
7. **Reproducibility**: pin `graph_version_id` + input data hash in the PDF footer. Same inputs → same PDF.

## 6. Frontend (TypeScript + React)

Suggested feature modules:

- `@/features/graph` – Cytoscape or Sigma canvas, filters (pillar, classification, jurisdiction, period, format), search, node detail panel.
- `@/features/compliance` – adaptive regulatory engine UI: input form → results table with source citations.
- `@/features/carbon` – carbon calculator UI: upload activity data (CSV/Excel), select EF library, view per-scope results.
- `@/features/iso` – ISO catalogue browser with version/status tracking.
- `@/features/formats` – disclosure format matrix view (which format applies where, when).
- `@/features/export` – PDF/XBRL/JSON-LD export with metadata preview.
- `@/features/agent` – chat-style agent UI that returns structured answers, with "verified fact / calculated value / assumption / unresolved question" labels shown inline.

API client: generated from the OpenAPI spec via `openapi-typescript-codegen` for type safety across the TypeScript↔DRF boundary.

## 7. AI agent layer

Keep the agent **deterministic where it must be**, probabilistic where it helps:

- **Deterministic**: regulatory filtering, carbon math, version/status checks on ISOs, PDF metadata. These are pure code, not LLM calls.
- **LLM-assisted**: explaining terms, comparing mandatory vs. recommended, drafting narrative sections, detecting inconsistent terminology, drafting compliance summaries.
- **Contract**: every LLM response is wrapped in a JSON envelope with a `claim_type` field: `verified_fact | calculated_value | assumption | unresolved_question`. The frontend renders these with distinct visual styling so users never mistake an assumption for a verified fact.
- **Tool use**: give the agent access to the same service-layer functions the UI uses (regulatory filter, carbon calc, ISO lookup). It must call the real functions, not recall from memory.

## 8. Data integrity enforcement

Baked into Django ORM / services, not just docs:

- `Requirement` cannot be marked `MANDATORY` without a `source_url` or `regulation_id`.
- `ISO_Standard` cannot be `MANDATORY` without an `Obligation_Context` row.
- `Emission_Factor` requires unit, source, geographic applicability, and reference year.
- `Calculation_Record` is immutable once written. Corrections create a new record with `supersedes_id`.
- `Relationship` rows with `valid_to` set are kept, never deleted (historical traceability).
- Conflicting `Evidence` rows in the same context are flagged with a `conflict_group_id` and surfaced in the UI.

## 9. Deployment

- docker-compose for local dev: postgres, neo4j or AGE, redis, backend, frontend, worker.
- Celery + Redis for async jobs: PDF rendering, large XBRL generation, ESEF validation.
- OpenAPI spec served at `/api/docs/` and consumed by the TypeScript client codegen.
- CI runs: `ruff`, `mypy`, `pytest`, `eslint`, `tsc`, `vitest`, and a Playwright smoke test that renders a sample PDF.

## 10. Phased delivery plan

- **Phase 0 (2 weeks)** – Schema + Django models + DRF + Cytoscape shell. No engine, just browse.
- **Phase 1 (4 weeks)** – Carbon engine + activity data upload + scope roll-up.
- **Phase 2 (4 weeks)** – Regulatory engine + `Obligation_Context` + ISO catalogue.
- **Phase 3 (3 weeks)** – Disclosure format matrix + ESEF/XBRL/JSON-LD emitters.
- **Phase 4 (3 weeks)** – PDF pipeline + reproducibility + audit metadata.
- **Phase 5 (4 weeks)** – AI agent layer + claim-type envelopes + agent UI.
- **Phase 6 (2 weeks)** – CI, docs, sample dataset, smoke tests, handoff.

## 11. Open questions to confirm before Phase 0

- Graph storage: Postgres + AGE (single engine, simpler ops) vs. Neo4j (native Cypher, better for deep traversal). Default proposal: AGE for v1.
- Is the app multi-tenant (many organizations) or single-organization? Affects `Organization` scoping and permissions.
- Which reporting frameworks are in scope for v1: GRI, SASB, TCFD/ISSB, CSRD/EU Taxonomy, GHG Protocol? Default proposal: GRI + GHG Protocol + TCFD/ISSB first.
- Emission factor library: build internal EF table, or ingest EPA / IEA / DEFRA published factors? Default proposal: import IEA + DEFRA, store as `Emission_Factor` rows with source + reference year.

## 12. Decisions locked for Phase 0

These are the recommended defaults for the four open questions above. Confirm with your friend before Phase 0; each can be revisited in later phases without rework because the data model was designed to stay framework- and storage-agnostic.

### 12.1 Graph storage

**Decision: Postgres + Apache AGE.**

- Single engine for relational + graph, one backup, one CI pipeline.
- AGE's openCypher handles the expected 2–4 hop traversals (Term → Requirement → Obligation_Context → Jurisdiction, Term → ISO_Standard → Standard) well.
- The `Relationship` table remains the source of truth; if AGE ever becomes a bottleneck (traversal >500ms on the largest jurisdiction), migrate the graph layer to Neo4j without touching the relational schema.
- Revisit only after Phase 2 benchmarking.

### 12.2 Tenancy model

**Decision: multi-tenant schema, single-tenant behavior for v1.**

- Add `org_id` to `Obligation_Context`, `Activity_Data`, `Calculation_Record`, and `Organization` profile from day one.
- Default to one active tenant in v1; add a DRF permission class that filters by the requesting org in a later phase.
- This avoids a rework when the second organization joins.

### 12.3 v1 framework scope

**Decision: GRI + GHG Protocol + TCFD/ISSB. SASB and CSRD/EU Taxonomy are v1.5 add-ons.**

- GRI gives the widest E/S/G term coverage and the data-table structure.
- GHG Protocol is mandatory for the carbon engine.
- TCFD/ISSB covers the climate/financial disclosure angle that listed-company investors now ask for.
- SASB adds a large industry-specific taxonomy (77+ topics) — defer until the core graph + carbon + regulatory engine are proven.
- CSRD/EU Taxonomy adds ESEF/iXBRL complexity; defer until the PDF/XBRL pipeline (Phase 4) is solid.
- Data model rule: adding a new framework = a new `Framework` node + its `Obligation_Context` rows, never a schema change.

### 12.4 Emission factor library

**Decision: import IEA + DEFRA published factors, store as `Emission_Factor` rows, with a user-provided EF override path.**

- Create an idempotent Celery import task that upserts by (`gas`, `unit`, `source`, `reference_year`).
- Each `Emission_Factor` row carries `gas`, `unit`, `EF_value`, `source` (IEA/DEFRA name + URL), `geographic_applicability`, `reference_year`, `methodology`. This satisfies the Specification's data-integrity rule that every EF has a documented unit and source.
- User-provided EFs are allowed with `source = "user_provided"` plus a documented justification; the `Calculation_Record` preserves which EF was used so the math stays auditable.
- Pin the reference year; show it in the PDF metadata block so reports are reproducible.

### 12.5 Phase 0 start checklist

With these four decisions locked, Phase 0 (2 weeks) can start immediately:

- [ ] docker-compose: postgres + AGE extension + redis + backend + frontend + worker.
- [ ] Django project with apps: `knowledge`, `regulatory`, `carbon`, `orgs`, `reports`, `ai`, `audit`.
- [ ] Migrations for all core entities + `Obligation_Context` + `Graph_Version` (with `org_id` on every per-org table).
- [ ] DRF read-only endpoints for browsing the knowledge graph.
- [ ] React + TypeScript + Vite shell with Cytoscape canvas and filter bar.
- [ ] OpenAPI spec + `openapi-typescript-codegen` client.
- [ ] CI: ruff, mypy, pytest, eslint, tsc, vitest.
- [ ] Sample seed dataset: 20 ESG terms, 5 requirements, 3 ISOs, 2 jurisdictions, 1 reporting period.
