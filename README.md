# Deal Intake & Explorer

Small full-stack app for ingesting messy CRE deal data, normalizing it, and exploring the results.

## Setup

### 1) Start Postgres + API (Docker Compose)

```bash
docker compose up --build
```

The API will be on `http://localhost:8000`.

### 2) Run the React app

```bash
cd frontend
npm install
npm run dev
```

Optional: override the API base URL.

```bash
set VITE_API_BASE_URL=http://localhost:8000
```

Visit `http://localhost:5173`.

### Local (no Docker)

- Create a Postgres DB named `deals`
- Set `DATABASE_URL` (example):

```bash
set DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/deals
```

- Install backend deps and run:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Architecture overview

- **Backend**: FastAPI + SQLAlchemy 2.0 + Postgres
  - Tables: `tenants`, `properties`, `deals`
  - `/deals/import` normalizes & validates raw rows and deduplicates on `(tenant, property, lease_start_date)`
  - `/deals` supports filters, pagination, and sorting
  - `/analytics/market-summary` returns lightweight rollups
- **Frontend**: React + TypeScript + Tailwind
  - Import page for raw JSON intake
  - Deals explorer with filters + pagination
  - Market summary page with stat cards

## Key tradeoffs

- **Normalization heuristics**: rent parsing uses simple heuristics (e.g., `/mo` implies monthly, large numbers default to monthly when size is known). This keeps ingestion robust without overfitting.
- **Dedup strategy**: a unique constraint + query on `(tenant, property, lease_start_date)` keeps logic simple but may allow duplicates when dates are missing.
- **Analytics**: average rent only (median skipped) to keep the endpoint light and predictable.

## What I'd do next

- Add tests for normalization edge cases and importer behavior.
- Store raw source payloads for traceability + audit.
- Add background job imports and basic auth.
- Add lightweight charts and URL-synced filters.
