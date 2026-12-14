---
name: esg-adaptive-graph
description: Build and maintain an adaptive ESG knowledge graph website. Connect ESG terminology, mandatory requirements, recommended practices, regulatory jurisdictions, reporting standards, carbon accounting, and disclosure data formats.
---

# ESG Adaptive Graph Website Skill

## 1. Mission

Build an interactive ESG knowledge graph website that organizes Environmental, Social, and Governance information through explicit relationships.

The website must distinguish:

- Mandatory legal and regulatory requirements.
- Voluntary standards and recommended practices.
- Reporting frameworks.
- Carbon accounting methodologies.
- Jurisdiction-specific applicability.
- Effective dates and implementation phases.
- Disclosure data formats and filing requirements.

- Disclosures are published through one or more **data formats** (see Section 7).
- The app produces a **PDF export** of the current view, compliance summary, carbon report, or disclosure package as a final deliverable.

The graph must adapt to the selected jurisdiction, organization profile, industry, reporting period, and applicable regulatory framework.

## 2. Core Design Principles

### 2.1 Graph-based knowledge representation

Represent ESG information as nodes and typed relationships rather than isolated glossary entries.

Primary node types:

| Node | Description |
| --- | --- |
| ESG Pillar | Environmental, Social, Governance |
| ESG Term | Defined ESG terminology |
| Requirement | An obligation imposed by a rule or regulation |
| Recommendation | Voluntary or recommended practice |
| Regulation | Legal or regulatory instrument |
| Standard | Technical or reporting standard |
| Framework | Reporting or disclosure framework |
| Emission Category | Carbon accounting classification |
| Organization | Reporting entity |
| Jurisdiction | Country or regulatory territory |
| Reporting Period | Applicable reporting year |
| Evidence | Supporting document or measurement |
| Disclosure Format | Data or document format used to file, tag, or publish ESG disclosures |
| ISO_Standard | An individual ISO (or ISO/IEC) standard, e.g. ISO 14001, ISO 14064-1, ISO 37001, referenced in an ESG report |

### 2.2 Typed relationships

Use explicit relationship types:

- `BELONGS_TO`
- `DEFINED_BY`
- `REQUIRED_BY`
- `RECOMMENDED_BY`
- `APPLIES_TO`
- `VALID_IN`
- `EFFECTIVE_FROM`
- `SUPERSEDES`
- `IMPLEMENTS`
- `MEASURED_BY`
- `REPORTED_UNDER`
- `CALCULATED_FROM`
- `ASSURED_BY`
- `FILED_IN_FORMAT`
- `TAGGED_WITH`

Never infer that two ESG concepts are equivalent merely because they have similar names.

## 3. ESG Knowledge Structure

### Environmental

Include:

- Greenhouse gas emissions
- Energy consumption
- Water management
- Waste management
- Pollution prevention
- Biodiversity
- Climate risk
- Resource efficiency

### Social

Include:

- Labor rights
- Occupational health and safety
- Human rights
- Diversity and inclusion
- Employee training
- Supply-chain responsibility
- Customer privacy
- Community engagement

### Governance

Include:

- Board independence
- Business ethics
- Anti-corruption
- Risk management
- Internal controls
- Data transparency
- Shareholder rights
- Executive remuneration

## 4. Mandatory Requirements vs. Recommendations

Every requirement-related node must have a classification:

`MANDATORY`, `RECOMMENDED`, `VOLUNTARY`, or `NOT_APPLICABLE`.

The classification must be contextual, not permanently attached to a generic ESG term.

For example:

A sustainability report may be mandatory for one organization under a particular jurisdiction and reporting period, while remaining voluntary for another organization.

Each obligation should contain:

- Legal or regulatory source.
- Applicable jurisdiction.
- Applicable organization type.
- Industry scope.
- Effective date.
- Reporting period.
- Compliance deadline, where applicable.
- Required disclosure or evidence.
- Assurance requirements.
- Source URL or document reference.

Do not label a recommendation as a legal obligation without supporting regulatory evidence.

## 5. Carbon Accounting Knowledge Graph

### 5.1 Five practical emission categories

Create five separate operational categories:

1. **Stationary Combustion Emissions**

   - Fuel combustion in fixed equipment.
   - Typically Scope 1.

2. **Mobile Combustion Emissions**

   - Fuel combustion in vehicles and mobile equipment.
   - Typically Scope 1.

3. **Process and Fugitive Emissions**

   - Industrial process emissions and unintended releases.
   - Typically Scope 1.

4. **Purchased Energy Emissions**

   - Purchased electricity, steam, heating, and cooling.
   - Typically Scope 2.

5. **Value Chain Emissions**

   - Upstream and downstream emissions.
   - Typically Scope 3.

Important: These five categories are practical operational groupings, not the official three GHG Protocol scopes. Scope 3 contains 15 reporting categories.

### 5.2 Official GHG Protocol scopes

Represent the three scopes independently:

- Scope 1: Direct emissions from owned or controlled sources.
- Scope 2: Indirect emissions from purchased energy.
- Scope 3: Other indirect value-chain emissions.

Relationships must allow one practical emission category to connect to its applicable scope or scopes.

### 5.3 Carbon calculation engine

Support the general calculation:

```text
E_total = sum_i ( A_i * EF_i * GWP_i )
```

Where:

- `A_i`: Activity data.
- `EF_i`: Emission factor.
- `GWP_i`: Global Warming Potential.
- `E_total`: Calculated emissions, expressed in an appropriate CO2-equivalent unit.

Also support:

```text
E_total = E_Scope1 + E_Scope2 + E_Scope3
```

Store the emission factor's source, geographical applicability, reference year, gas coverage, unit, and calculation methodology.

Never combine incompatible units or emission-factor boundaries without an explicit conversion or methodological justification.

## 6. Standards and Frameworks Database

Create individual nodes for:

| Standard / Framework | Main purpose |
| --- | --- |
| GRI | Sustainability impact reporting |
| SASB | Industry-specific sustainability disclosure |
| TCFD | Climate-related financial disclosure recommendations |
| ISSB | Global sustainability disclosure standards board |
| IFRS S1 | General sustainability-related financial disclosures |
| IFRS S2 | Climate-related financial disclosures |
| GHG Protocol | Greenhouse gas accounting methodology |
| ISO 14001 | Environmental management systems |
| ISO 14064-1 | Organizational greenhouse gas quantification and reporting |
| ISO 14067 | Product carbon footprint |
| ISO 50001 | Energy management systems |

For each standard, maintain:

- Official name.
- Abbreviation.
- Issuing organization.
- Current version.
- Publication date.
- Effective date.
- Scope of application.
- Related requirements.
- Related terminology.
- Official reference URL.

Do not assume that a standard is legally mandatory simply because it is widely adopted.

## 6.1 ISO Standards Catalogue

ISO is a voluntary family of standards. No ISO standard is legally mandatory by itself; its mandatory status arises only when a **regulation, regulator, framework, or contract** requires compliance with a specific ISO in a given jurisdiction and reporting period. Model each ISO as a first-class `ISO_Standard` node and resolve its legal status through its relationships.

### ISO_Standard node attributes

- ISO number (e.g., `14001`, `14064-1`, `37001`).
- Full official title.
- Pillar classification: `Environmental`, `Social`, `Governance`, or `Cross-cutting`.
- Issuing body: ISO (or ISO/IEC where applicable).
- Current version and edition.
- Publication / effective date.
- Status: `Active`, `Under development`, `Withdrawn`, `Superseded`.
- Superseded-by reference, where applicable.
- Related requirements, standards, and frameworks.
- Official ISO catalogue reference URL.

### Core ISO catalogue (by pillar)

**Environmental**

| ISO | Domain |
| --- | --- |
| ISO 14001 | Environmental management systems (EMS) |
| ISO 14004 | EMS principles, system, and general guidelines |
| ISO 14040 / 14041 / 14042 / 14043 / 14044 / 14045 / 14046 / 14047 / 14052 | Life Cycle Assessment (LCA) |
| ISO 14064-1 | Organization-level GHG quantification and reporting |
| ISO 14064-2 | Project-level GHG quantification |
| ISO 14064-3 | Verification / audit of GHG statements |
| ISO 14065 | Conformity assessment – GHG verification bodies |
| ISO 14066-1 / 14066-2 | Competence of GHG auditors |
| ISO 14067 | Product carbon footprint |
| ISO 14068-1 | Carbon-neutral claims |
| ISO 14069 | Carbon footprints of organizations |
| ISO 14070 | Principles and process framework for EMS |
| ISO 50001 | Energy management systems (EnMS) |

**Social**

| ISO | Domain |
| --- | --- |
| ISO 26000 | Social responsibility guidance (guidance, not certifiable) |
| ISO 45001 | Occupational health and safety management |
| ISO 22301 | Business continuity |

**Governance**

| ISO | Domain |
| --- | --- |
| ISO 37001 | Anti-bribery management systems |
| ISO 37002 | Whistleblowing systems |
| ISO 37003 | Anti-bribery third-party due diligence |
| ISO 27001 / 27002 | Information security management |
| ISO 27017 / 27018 | Cloud security / PII in public cloud |
| ISO 27701 | Privacy information management (PII) |
| ISO 9001 | Quality management (often bundled, rarely a direct ESG disclosure item) |
| ISO 19011 | Auditing management systems |
| ISO 55000 / 55001 / 55002 | Asset management |
| ISO/IEC 42001 | AI management systems (emerging governance) |

**Supply chain and resilience**

| ISO | Domain |
| --- | --- |
| ISO 28000 / 28002 / 28003 / 28004 / 28005 | Supply-chain security |

### Rule of thumb

- A typical corporate ESG report (CSRD, GRI, SASB, TCFD/ISSB, GHG Protocol) cites **5–10** ISOs: `14001`, `14064-1`, `14064-3`, `14067`, `50001`, `45001`, `37001`, `37002`, `27001`/`27701`, `26000` (as guidance).
- Sector-specific or deeper scopes (urban sustainability, healthcare, supply chain, AI) can pull in **15–25+** ISOs.

### Graph rules for ISO_Standard

- Link each `ISO_Standard` node to its pillar via `BELONGS_TO`.
- Link ISOs to requirements via `REQUIRED_BY` (mandatory in a jurisdiction/period) or `RECOMMENDED_BY` (voluntary / guidance-only).
- Never mark an ISO as `MANDATORY` without a traceable regulation, framework, or contract reference.
- Track superseded ISOs with `SUPERSEDES` so historical traceability is preserved.
- Where a report claims "carbon neutral" or a similar outcome, the claim must link to the relevant ISO (e.g., `ISO 14068-1`) and be marked `RECOMMENDED` or `VOLUNTARY` unless a regulator or client contract mandates it.

## 7. Disclosure Data Formats

Track the data formats through which ESG disclosures are published, filed, tagged, or exchanged. Common formats fall into three buckets.

### 7.1 Human-readable documents

- PDF or HTML sustainability report (most common public artifact; the app can also produce a PDF export of the current view or disclosure package — see 7.5).
- Word / PPT decks for investor or board audiences

### 7.2 Machine-readable / XML standards (often required or encouraged by regulators)

- **ESEF (EU Sustainability Reporting)**: XHTML with inline XBRL tags; mandated under the EU CSRD regime.
- **iXBRL**: Inline XBRL embedding structured data inside HTML; used by ESEF and some securities filings.
- **XBRL**: Pure XBRL instance documents; used in US SEC filings and some jurisdictional ESG submissions.
- **XBRL ESG taxonomy extensions**: e.g., EU taxonomy extension, or GHG Protocol-aligned taxonomies (ISSB-aligned).
- **JSON-LD**: Used by some platforms for knowledge-graph style ESG data exchange.
- **CSV / Excel**: Underlying disclosure datasets attached to or feeding the XML filings.

### 7.3 Structured metric and data formats

- **GHG Protocol / ISO 14064 data tables** (often delivered as Excel or CSV behind the scenes).
- **CDSB content codes** embedded in the report.
- **GRI data tables** (HTML or spreadsheet appendix).
- **Taxonomy alignment checklists** (EU Taxonomy, SASB, TCFD) - usually delivered as structured tables.

### 7.4 Jurisdictional examples

- EU CSRD filers: ESEF XHTML + XBRL tags.
- US SEC (proposed climate disclosure rules): XBRL / HTML.
- ISSB (IFRS S1/S2): HTML-based with structured data fields, often machine-readable.
- Voluntary GRI/SASB reports: usually PDF/HTML with optional structured data appendices.

### 7.5 PDF Export

The application must produce a PDF export as a first-class output artifact. This complements, not replaces, the machine-readable formats listed in 7.1–7.3.

Supported exports:

- **Full disclosure package**: A PDF rendering of the complete ESG report for the selected organization, jurisdiction, reporting period, and framework, including all applicable disclosure data tables, GRI/SASB references, carbon tables, and evidence references.
- **Compliance summary**: A PDF of the adaptive regulatory engine results — applicable regulations, mandatory vs. recommended status, deadlines, and disclosure format requirements.
- **Carbon accounting report**: A PDF of the carbon calculation engine outputs, including per-category breakdowns, emission factor sources, GWP values, and CO2-equivalent totals.
- **Graph snapshot**: A PDF export of the current graph view (selected nodes, relationships, and filters).
- **Disclosure format matrix**: A PDF of the format applicability matrix for the current context.

Requirements for PDF export:

- Must include the jurisdiction, organization, reporting period, and effective date of all cited regulations at the time of export.
- Must list the disclosure data format(s) that apply (from Section 7.4) and whether the PDF is a human-readable rendering of a mandatory machine-readable filing or a separate voluntary deliverable.
- Must include a "Generated" metadata block: generation timestamp, source data version, data cutoff date, and which standards/frameworks were used.
- Must not silently drop "UNKNOWN" or "NOT_APPLICABLE" entries — they must appear explicitly in the export with a reason.
- Must be reproducible: the same input context must yield the same PDF for a given data snapshot version.
- Must link back to evidence and source URLs embedded in the graph so that PDF readers can trace every claim.

## 7.6 Graph rules for disclosure formats

- Model each format as a `Disclosure Format` node with:
  - Format name.
  - MIME / technical family (XML, XBRL, HTML, JSON, CSV, PDF, PPTX, ...).
  - Governing body or issuing regulation.
  - Jurisdiction(s) of applicability.
  - Effective date.
  - Whether the format is mandatory, recommended, or voluntary in that jurisdiction.
  - Example submission URL or portal.
- Link formats to requirements with `FILED_IN_FORMAT` and to structured data fields with `TAGGED_WITH`.
- Never assert that a format is mandatory without a traceable regulatory source.
- Where two formats apply to the same obligation in the same jurisdiction, record both and flag the precedence rule.

## 8. Adaptive Regulatory Engine

The website must support contextual filtering.

Input dimensions:

- Jurisdiction.
- Organization type.
- Listed or non-listed status.
- Industry.
- Organization size.
- Reporting year.
- Applicable reporting framework.

The engine should determine:

1. Which regulations apply.
2. Which obligations are mandatory.
3. Which recommendations are relevant.
4. Which reporting standards are applicable.
5. Which disclosure deadlines are relevant.
6. Which evidence is required.
7. Which obligations have not yet become effective.
8. Which disclosure data formats are required or recommended for filing.

Every result must include its regulatory source and applicability conditions.

When information is insufficient, return `UNKNOWN` rather than assuming compliance or non-compliance.

## 9. Website Interface

### Main graph interface

Provide an interactive graph with:

- Zoom and pan.
- Node selection.
- Relationship highlighting.
- Search.
- Filtering by ESG pillar.
- Filtering by mandatory/recommended status.
- Filtering by jurisdiction.
- Filtering by reporting period.
- Filtering by disclosure data format.
- Expand and collapse related nodes.

### Node detail panel

When a node is selected, display:

- Definition.
- Classification.
- Regulatory status.
- Related standards.
- Related requirements.
- Related emission categories.
- Related disclosure formats.
- Applicability.
- Effective dates.
- References and evidence.

### Adaptive views

Provide separate views:

1. ESG Overview
2. Regulatory Compliance
3. Carbon Accounting
4. Standards and Frameworks
5. Organization Compliance Map
6. Reporting Preparation
7. Disclosure Format Matrix
8. PDF Export

## 10. Data Architecture

Use a normalized relational database or graph database.

Recommended core entities:

- `ESG_Term`
- `ESG_Pillar`
- `Requirement`
- `Recommendation`
- `Regulation`
- `Standard`
- `Framework`
- `Emission_Category`
- `GHG_Scope`
- `Emission_Factor`
- `Organization`
- `Jurisdiction`
- `Reporting_Period`
- `Evidence`
- `Relationship`
- `Disclosure_Format`
- `ISO_Standard`

Keep terminology separate from legal obligations.

A term should not be assigned a permanent mandatory status. Its legal status must be resolved through its relationships with regulations, jurisdictions, organizations, reporting periods, and disclosure formats. The same holds for `ISO_Standard` nodes: an ISO's mandatory status is resolved through `REQUIRED_BY` / `RECOMMENDED_BY` edges to regulations, frameworks, or contracts in a given context, never permanently attached to the ISO itself.

## 11. Data Integrity and Verification

Implement these rules:

- Every mandatory requirement must have a traceable legal or regulatory source.
- Every recommendation must identify its originating framework or guidance.
- Every standard must have a version identifier.
- Every regulatory obligation must have an effective date or an explicitly unknown date.
- Every emission factor must have a documented unit and source.
- Every carbon calculation must preserve its input data and methodology.
- Superseded regulations must remain historically traceable.
- Conflicting sources must be flagged for review.
- Missing information must never be silently fabricated.
- Every disclosure format reference must identify the governing body or regulation that mandates or recommends it, plus the jurisdiction and effective date.
- Every `ISO_Standard` node must carry its ISO number, full title, pillar, issuing body, current version, publication/effective date, and status (`Active`, `Under development`, `Withdrawn`, `Superseded`).
- No `ISO_Standard` may be marked `MANDATORY` without a traceable `REQUIRED_BY` edge to a regulation, framework, or contract in a specific jurisdiction and reporting period.
- Superseded ISOs remain historically traceable via `SUPERSEDES`.

## 12. AI Agent Responsibilities

The AI agent should be able to:

- Explain ESG terminology.
- Compare mandatory and recommended practices.
- Generate relationship graphs.
- Identify potentially applicable regulations.
- Explain the relationship between GHG scopes and operational emission categories.
- Calculate emissions from supplied activity data and verified factors.
- Identify missing reporting evidence.
- Detect inconsistent terminology.
- Identify outdated standards and regulations.
- Generate compliance summaries.
- Generate PDF exports of the current view, compliance summary, carbon report, or disclosure package, with metadata including jurisdiction, reporting period, generation timestamp, data version, and source citations.
- Recommend the appropriate disclosure data format(s) for a given jurisdiction, framework, and reporting period.
- Distinguish verified facts, calculated values, assumptions, and unresolved questions.
- Identify which ISO standards are cited in a report, verify each ISO's current version and status, and flag superseded or withdrawn ISOs.
- Resolve the mandatory vs. voluntary status of each ISO in the context of the selected jurisdiction, organization, and reporting period.

## 13. Acceptance Criteria

The website is acceptable when:

1. ESG terminology is represented as connected graph nodes.
2. Mandatory and recommended practices are distinguishable.
3. Regulatory applicability is jurisdiction- and date-dependent.
4. The five practical carbon emission categories are separately represented.
5. The three official GHG scopes remain distinct.
6. Disclosure data formats (ESEF, iXBRL, XBRL, JSON-LD, CSV/Excel, PDF/HTML, GRI/SASB data tables, etc.) are first-class nodes linked to requirements, standards, jurisdictions, and effective dates.
7. The adaptive regulatory engine can filter by disclosure format.
8. Superseded and conflicting sources remain traceable.
9. The app can produce a PDF export of the current view, compliance summary, carbon accounting report, disclosure package, and graph snapshot — with full metadata (jurisdiction, reporting period, generation timestamp, data version, source citations) and explicit "UNKNOWN"/"NOT_APPLICABLE" handling.
10. Every ISO standard referenced in a report is modeled as a first-class `ISO_Standard` node with its ISO number, pillar, issuing body, current version, publication/effective date, status, and a traceable mandatory/voluntary classification resolved through `REQUIRED_BY` / `RECOMMENDED_BY` edges in the selected jurisdiction and reporting period.
