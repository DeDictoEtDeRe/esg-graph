# Session Log - ESG Adaptive-Graph App

**Session:** 2026-12-13 -> 2026-12-14
**Final app location:** `E:\CurriculumArtisAutomatorum\Linguae\esg-graph`
**Documents:** `F:\Fasciculi\Orly`

---

## 1. Deliverables

| Artifact | Location | Notes |
|---|---|---|
| Specification.md | F:\Fasciculi\Orly\Specification.md | ESG adaptive-graph skill spec (renamed from SKILL.md) |
| TechnicalDetail.md | F:\Fasciculi\Orly\TechnicalDetail.md | Django + TypeScript implementation proposal + Decisions locked |
| Application | E:\CurriculumArtisAutomatorum\Linguae\esg-graph | Django 5 + DRF backend, React + TS + Vite + Cytoscape frontend |

## 2. Chronological actions

### Documents
1. Wrote SKILL.md from the user-provided esg-adaptive-graph specification.
2. Added Section 7 Disclosure Data Formats (human-readable, machine-readable XML/XBRL, structured metric formats, jurisdictional examples).
3. Added PDF Export section (export types, metadata block, reproducibility rules) and renumbered subsequent sections.
4. Added ISO_Standard node type, Section 6.1 ISO Standards Catalogue, data-architecture and integrity rules, AI-agent responsibilities, and acceptance criteria.
5. Copied SKILL.md to F:\Fasciculi\Orly\SKILL.md.
6. Renamed F:\Fasciculi\Orly\SKILL.md to Specification.md; created TechnicalDetail.md there (Django/TS stack, architecture, data model, carbon engine, disclosure/PDF pipeline, AI layer, integrity rules, deployment, phased plan).
7. Appended "Decisions locked for Phase 0" to TechnicalDetail.md: Postgres + AGE, multi-tenant schema / single-tenant behavior, GRI + GHG Protocol + TCFD/ISSB, IEA/DEFRA emission-factor import, Phase 0 checklist.

### Application build (Python, per user request)
8. Scaffolded Django project (settings, urls, i18n en / zh-TW), knowledge-graph data model with a single Relationship table and ObligationContext.
9. Seeded bilingual dataset: 4 jurisdictions, 6 standards, 5 emission categories, 18 relationships, 5 obligation contexts, 32 nodes.
10. Implemented DRF endpoints: /api/graph/, /api/graph/node/{slug}/, /api/graph/search/, /api/graph/filter/.
11. Scaffolded React + TypeScript + Vite frontend with i18next + Cytoscape graph, node detail panel, and filters.
12. Verified tsc --noEmit and vite build (58 modules); ran migrations + seed; confirmed API returns 32 nodes / 18 edges.
13. Wrote README.md with how-to-run.

### Relocation and runtime fixes
14. Moved the whole esg-graph folder to E:\CurriculumArtisAutomatorum\Linguae\esg-graph.
15. Fixed npx PowerShell execution-policy issue (documented RemoteSigned / Bypass / direct-binary options).
16. Fixed missing react-i18next dependency: declared it in package.json, installed, and repaired a BOM that PowerShell Set-Content had introduced into package.json (broke Node JSON parser / Vite startup).
17. Fixed Vite binding to IPv6 ::1 only - set host: true in vite.config.ts so it listens on 127.0.0.1.
18. Fixed node overlap: switched layout, added label backgrounds, CJK font-family, cy.fit(), and per-element lang attributes.
19. Language fix (zh-TW): normalized any zh-* browser locale to zh-TW; the "button not clickable" symptom was that initReactI18next was never wired, so t() rendered raw keys - fixed with i18n.use(initReactI18next) + supportedLngs: ["en","zh-TW"]. Verified with a headless browser that clicking the zh-TW button flips <html lang>, title, and UI strings.
20. Fixed invisible linkages: root cause was an API/shape mismatch - the backend returns each edge as a 3-tuple [source, target, rel], but the frontend read e.source/e.target/e.rel (all undefined), so Cytoscape dropped all 18 edges. Changed GraphEdge to a 3-tuple type and read e[0]/e[1]/e[2]. Added per-relation edge colors, a relationship legend, hover-to-highlight, and edge-click selection. Verified edges render via headless screenshot.
21. Localized node types, filters, and linkages into Traditional Chinese: added node.* and rel.* keys to both en and zh-TW resource bundles, and routed the legend + on-canvas edge labels through t(). Verified no English tokens leak when zh-TW is active.

## 3. Key files (frontend src/)
- App.tsx - graph render, layout, styles (per-type node colors, per-relation edge colors, CJK fonts, hover/click handlers, legends, lang sync).
- i18n.ts - en + zh-TW bundles; LanguageDetector with convertDetectedLanguage (any zh-* -> zh-TW); initReactI18next.
- api.ts - API client; GraphEdge = [string, string, string].
- main.tsx, index.css - entry + base styles.

## 4. How to run
    Terminal 1 - backend
    cd "E:\CurriculumArtisAutomatorum\Linguae\esg-graph\backend"
    .venv\Scripts\python manage.py runserver 127.0.0.1:8000 --noreload

    Terminal 2 - frontend
    cd "E:\CurriculumArtisAutomatorum\Linguae\esg-graph\frontend"
    npx vite --port 5173      # or: node node_modules\vite\bin\vite.js --port 5173

Then open http://localhost:5173. Re-seed with manage.py seed if the DB looks empty.

## 5. Open items / not yet built
- Carbon calculation engine (activity data -> scope roll-up) - highest-value next step; schema already supports it.
- Regulatory filter UI (jurisdiction / org-type / period form against ObligationContext).
- ESEF / XBRL / JSON-LD emitters and the PDF pipeline (Section 7.5 of the spec).
- AI agent layer (explain/compare/calculate/gap-detect with claim_type envelopes).
- Optional: CJK font stack for the right-hand detail panel text.
- Two servers (Django :8000, Vite :5173) were last started in-session; confirm they are up before testing.

## 6. Environment notes
- Bundled Node: C:\Users\fuhja\AppData\Local\Programs\AgnesCode\resources\slide_export_runtime\node\node.exe (the resources\bin\node shim is not a valid Win32 exe).
- PowerShell 5.1 is the shell; .bat wrappers used to launch Vite; --noreload used for Django to avoid orphan reloader processes.
- write/edit tools are sandboxed to the workspace; file changes under E:\ and F:\ were made via shell (user-requested external destinations).
---

## 7. 2026-12-14 09:34 - 10:00 - Re-verify project under new path and create unified startup script

**Context:** User requested to run the project at its new location `D:\CurriculumArsAutomata\LeCour12112026\esg-graph` and to write a script that starts both servers together. User also confirmed `Specification.md` and `TechnicalDetail.md` are already in the project folder.

### Actions taken

1. **Verified backend dependencies and environment**
   - Confirmed Python 3.12.10, Node v26.15.0, npm 11.21.3 on host.
   - Backend `requirements.txt`: Django 5.x + djangorestframework 3.15+.
   - Django not installed system-wide; `frontend\node_modules` already present.

2. **Created and populated virtual environment**
   ```powershell
   python -m venv D:\CurriculumArsAutomata\LeCour12112026\esg-graph\backend\.venv
   & "D:\...\backend\.venv\Scripts\python.exe" -m pip install -r "D:\...\backend\requirements.txt"
   ```
   Installed Django 5.2.20 + DRF 3.18.3 (with asgiref, sqlparse, tzdata).

3. **Ran migration + seed**
   ```text
   System check identified no issues (0 silenced).
   No migrations to apply.
   Seeded: 4 jurisdictions, 6 standards, 5 emission categories, 18 relationships, 5 obligation contexts.
   ```

4. **Smoke-tested API**
   - `http://127.0.0.1:8000/api/graph/?lang=en` -> 32 nodes / 18 edges
   - `http://127.0.0.1:8000/api/graph/node/req-csrd-report/?lang=zh-TW` -> name=CSRD 年度可持續發展報告, 3 neighbours, 2 contexts

5. **Started frontend**
   - `npm run dev` from `frontend\` -> Vite 5.4.21 ready on `http://127.0.0.1:5173/` (HTTP 200).

6. **Created unified startup script**
   - File: `C:\Users\Eric Fuh\.agnes\temporary\2026-12-14\20261214_2\work\run-esg-dev.ps1`
   - Wrapper: `C:\Users\Eric Fuh\.agnes\temporary\2026-12-14\20261214_2\work\_wrapper.ps1` (needed because the script path contains a space)
   - Script responsibilities:
     - Kill any process already listening on 8000 / 5173.
     - Create `backend\.venv` if missing.
     - Install backend deps from `requirements.txt`.
     - Install frontend `node_modules` if missing.
     - `manage.py migrate --noinput` + `manage.py seed`.
     - Start Django `runserver 127.0.0.1:8000 --noreload`.
     - Start Vite via `node_modules\.bin\vite.cmd --host --port 5173 --strictPort` (not via `cmd /c npm run dev`, which detaches and leaves a port-colliding orphan on rerun).
     - Wait up to 60 s for both URLs to return 2xx/3xx.
     - Watchdog loop with friendly warnings; Ctrl+C stops both servers and any spawned node children.
   - Fixed a PowerShell splatting bug: `Stop-PortOwners @8000,5173` parses `@8000` as a splat, so changed to `Stop-PortOwners @([int[]](8000, 5173))`.

7. **Diagnosed "frontend ends unexpectedly" symptom**
   - Old `cmd /c npm run dev` approach only tracks the short-lived cmd wrapper PID; the real Vite node child kept running.
   - On rerun, Vite was still bound to 5173 -> `Port 5173 is already in use` -> wrapper exits with an error, making it look like the frontend "ended unexpectedly".
   - Resolution: launch `vite.cmd` directly and pre-clean the ports.

8. **Confirmed Specification.md / TechnicalDetail.md already in project root**
   ```text
   D:\CurriculumArsAutomata\LeCour12112026\esg-graph\
   ├── LICENSE
   ├── README.md
   ├── SESSION_LOG.md
   ├── Specification.md
   ├── TechnicalDetail.md
   ├── run-dev.sh
   ├── backend\
   └── frontend\
   ```
   No move required; both files verified present at ~21 KB / ~13 KB.

### Running servers after this session
- Script PID: 25424 (watchdog)
- Backend PID: 26308 (python, port 8000)
- Frontend PID: 26084 (node, port 5173)

### Notes
- No privilege escalation was required for any step.
- The session moved the working location from the previously recorded `E:\CurriculumArtisAutomatorum\Linguae\esg-graph` to the new `D:\CurriculumArsAutomata\LeCour12112026\esg-graph`. Update the "Final app location" header above when the repo is committed.
