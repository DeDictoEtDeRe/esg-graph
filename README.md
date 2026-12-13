# ESG Adaptive Graph

A bilingual (English / 繁體中文) interactive ESG knowledge-graph app built from the
`Specification.md` and `TechnicalDetail.md` skill documents.

## Stack

- **Backend:** Django 5 + DRF + SQLite (PostgreSQL in production)
- **Frontend:** React + TypeScript + Vite, Cytoscape.js for graph rendering,
  `i18next` for English / Traditional Chinese.

## Layout

```
esg-graph/
├── backend/
│   ├── manage.py
│   ├── config/          # settings, urls, wsgi
│   ├── graph/           # models, views, seed command
│   │   ├── models.py    # Knowledge graph entities + Relationship table
│   │   ├── views.py     # DRF API endpoints
│   │   └── management/commands/seed.py
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── i18n.ts      # EN + zh-hant resource bundles
    │   ├── api.ts       # API client
    │   ├── App.tsx      # Main component (graph + detail panel)
    │   └── index.css
    ├── vite.config.ts
    └── package.json
```

## Running the backend

```bash
cd backend
# 1. Create venv and install dependencies (use uv or plain pip/venv)
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt      # Windows
.venv/bin/pip install -r requirements.txt           # Linux/macOS

# 2. Run migrations and seed the sample dataset
.venv/Scripts/python manage.py makemigrations graph
.venv/Scripts/python manage.py migrate
.venv/Scripts/python manage.py seed

# 3. Start the dev server
.venv/Scripts/python manage.py runserver 127.0.0.1:8000
```

The API is now available at:

- `http://localhost:8000/api/graph/?lang=en` — full node + edge list
- `http://localhost:8000/api/graph/node/<slug>/?lang=zh-hant` — node detail
- `http://localhost:8000/api/graph/search/?q=carbon&lang=en` — search
- `http://localhost:8000/api/graph/filter/?type=Standard&pillar=Environmental&lang=en`

## Running the frontend

```bash
cd frontend
npm install
npm run dev        # Vite dev server on http://localhost:5173 (proxies /api → :8000)
npm run build      # production build → dist/
npm run typecheck  # tsc --noEmit
```

Open `http://localhost:5173` in a browser. Use the language buttons in the top-right
to switch between English and 繁體中文. The backend returns language-appropriate
node names and labels via the `?lang=` query parameter.

## API reference

### `GET /api/graph/?lang=en|zh-hant`

Returns the full knowledge graph as a flat node list + edge list.

```json
{
  "nodes": [
    { "slug": "jur-eu", "name": "European Union", "type": "Jurisdiction", "pillar": null },
    { "slug": "req-csrd-report", "name": "CSRD Annual Sustainability Report", "type": "Requirement", "pillar": "Cross-cutting" }
  ],
  "edges": [
    ["req-csrd-report", "fw-csrd", "REPORTED_UNDER"],
    ["req-csrd-report", "jur-eu", "VALID_IN"]
  ],
  "lang": "en"
}
```

### `GET /api/graph/node/<slug>/?lang=en|zh-hant`

Returns a single node with its neighbours and obligation contexts.

```json
{
  "slug": "req-csrd-report",
  "name": "CSRD 年度可持續發展報告",
  "type": "Requirement",
  "pillar": "Cross-cutting",
  "neighbours": [
    { "slug": "fw-csrd", "name": "歐盟可持續發展報告指令", "type": "Framework",
      "rel": "REPORTED_UNDER", "direction": "out" }
  ],
  "contexts": [
    {
      "jurisdiction": "jur-eu", "org_type": "listed", "industry": "manufacturing",
      "reporting_period": "2025", "classification": "MANDATORY"
    }
  ]
}
```

### `GET /api/graph/search/?q=...&lang=en`

Case-insensitive substring match on node names and slugs.

### `GET /api/graph/filter/?type=...&pillar=...&lang=en`

Filter the node list by type and/or pillar.

## Data model

The backend implements the core entities from the Specification:

- `Jurisdiction`, `Organization`, `Framework`, `Standard`, `EmissionCategory`,
  `GHGScope`, `Requirement`, `Recommendation`, `Evidence`, `EmissionFactor`,
  `DisclosureFormat`
- `Relationship` (single edge table with `valid_from`/`valid_to` and `rel_type`)
- `ObligationContext` (contextual mandatory/recommended classification)
- `GraphVersion` (frozen snapshots for reproducible exports)

## Roadmap (next phases)

- [ ] Carbon calculation engine (`compute_total`, `compute_by_scope`)
- [ ] Regulatory filtering by jurisdiction + org type + period
- [ ] ISO catalogue browser (version/status tracking)
- [ ] ESEF / iXBRL / JSON-LD / CSV emitters
- [ ] Playwright / WeasyPrint PDF pipeline with reproducibility metadata
- [ ] AI agent layer with `claim_type` envelopes
- [ ] Neo4j or AGE migration (Phase 2 benchmarking)
