# Drishti — Brand & Market Intelligence OS for India

Type any company or product name. Drishti opens a live command centre that answers six questions:

1. What is happening on my website and store **right now**? (visitors, clicks, orders, revenue, conversion)
2. Where do I **rank** on every shelf that matters in India? (Google, Amazon.in, Flipkart, Nykaa, Meesho, Blinkit, Zepto, Instamart)
3. How are my **competitors** positioned, and what did they just do?
4. Where is my **potential market**? (TAM/SAM/SOM, city white space, Tier 1/2/3, festival windows)
5. Who are my **leads**, and why are people not buying? (lead scoring, micro-surveys, NPS)
6. What should I do this week, and **what is it worth in ₹**?

## What makes it one of a kind

| Generic tools | Drishti |
|---|---|
| Show a single source (GA4, Similarweb, Semrush) | One view across website, marketplaces, quick commerce, search, social and leads |
| Built for Western markets | Quick-commerce shelf rank, UPI/COD funnel, WhatsApp-first leads, Tier-2/3 city demand, festival seasonality |
| English sentiment | Hindi, Hinglish and regional-language sentiment |
| Charts | Ranked actions with ₹ impact and the evidence behind each |
| Unclear data provenance | Every number shows its source and freshness; DPDP Act 2023 compliant by design |

## What's in this folder

| Path | What it is |
|---|---|
| `MASTER_PROMPT.md` | The full build brief: modules, data and compliance strategy, scoring, architecture, UI/UX, pricing, 20-week plan, acceptance criteria. |
| `PHASE_1.md` | What Phase 1 delivered, what is real and what is still simulated, and what is next. |
| `api/` | FastAPI service: email-code and Google sign-in, multi-tenant Postgres with row-level security, brand graph and entity resolution, dashboard snapshot and live event stream. |
| `web/` | Next.js app: sign-in, brand onboarding, brand list and the live command centre. |
| `dashboard/index.html` | The original single-file UI prototype (no server needed). |
| `docker-compose.yml` | Postgres + API + web in one command. |

## Run it

With Docker:

```bash
docker compose up --build
```

Then open http://localhost:3000. With no email server configured, the sign-in code is shown on screen.

Without Docker (Postgres 16 on port 5433, Python 3.11+, Node 22):

```bash
cd api && pip install -e ".[dev]" && alembic upgrade head && uvicorn app.main:app --port 8000
```

```bash
cd web && npm ci && npm run build && npm start
```

Tests:

```bash
cd api && pytest -q
```

```bash
cd web && npx playwright test --trace off
```

The API tests use the database `drishti_test`, which they wipe and rebuild. The end-to-end tests expect the API on port 8000 and the web app on port 3000.

All dashboard figures are **simulated sample data** until real data sources are connected (Phases 2 and 3). Every API response says so in `provenance.mode`, and the dashboard shows a "Sample data" notice.
