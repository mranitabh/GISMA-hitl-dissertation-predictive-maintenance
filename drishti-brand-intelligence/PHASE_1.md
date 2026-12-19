# Phase 1 — Foundation

Scope from `MASTER_PROMPT.md` §11: monorepo, auth (email code + Google), multi-tenant Postgres, brand graph and entity resolution, the dashboard shell with mocked APIs, and design-system tokens.

## What is real

| Area | What works | Where |
|---|---|---|
| Sign-in by email code | 6-digit code, stored only as an HMAC hash, valid 10 minutes, single use, locked after 5 wrong tries, at most 3 codes per email per 10 minutes. The first sign-in creates the user and their workspace. | `api/app/routers/auth.py` |
| Google sign-in | OAuth code flow with signed state, server-side code exchange and ID-token verification; requires a verified email. Turned off until a client ID and secret are set. | `api/app/routers/auth.py` |
| Sessions | Signed session token (HS256) in an httpOnly, SameSite=Lax cookie, or as a Bearer token for API clients. Cookie requests that change data must send `X-Requested-With: drishti`, which blocks cross-site form posts. | `api/app/security.py` |
| Workspace isolation | Postgres row-level security with FORCE on every workspace table. Each request runs as a restricted role with the workspace ID set for that transaction only. A query with no workspace filter still returns only that workspace's rows, and writes into another workspace are rejected by the database. | `api/migrations/versions/0001_initial.py`, `api/app/db.py` |
| Brand graph | Typing a name produces its category (with confidence), price band, likely website and Instagram handle (marked as unchecked guesses), marketplace and Google search pages to track, and 5 to 8 ranked competitors with the reasons for each. The user confirms or edits all of it before anything is saved. | `api/app/resolver/`, `web/app/brands/new/` |
| Source registry | Every data source is listed with its method (API, licensed, crawl, internal) and legal basis. Only the internal catalogue is switched on in Phase 1. | `GET /v1/sources` |
| Audit log | Brand creation and deletion are recorded per workspace. | `audit_log` table |
| Command centre UI | All six sections of the prototype, rebuilt in React: live pulse, rankings, competitors, potential market, leads and surveys, next best actions. Works on phones (no sideways scroll at 390px) and in dark mode. | `web/app/brands/[id]/` |
| Live stream | Server-sent events over the same origin, reconnecting on its own. | `GET /v1/brands/{id}/live` |

## What is still simulated

- **Every number on the dashboard** (traffic, orders, ranks, sentiment, city demand, market size, leads, survey answers, rupee impact of actions). The simulator is deterministic per brand, so ranks don't jump between refreshes. Your confirmed brand name, category and competitors are real and drive the simulation. Each response carries `provenance.mode: "simulated"`, and the UI shows a "Sample data" notice.
- **The competitor catalogue** is a small curated set of fictional brands across seven categories. Phase 2 adds live sources through the same `Source` interface in `api/app/resolver/__init__.py`.
- **Website and Instagram guesses** are not checked against the internet yet.

## Tests

- **API (20 tests, real Postgres):** sign-in, lockout, rate limits, single-use codes, the Google flow with a mocked token exchange, CSRF header, workspace isolation at both the HTTP and database level, brand create/list/delete, validation, the snapshot shape, and the live stream, including the header that stops proxies buffering it.
- **End-to-end (2 Playwright tests, real browser, API and database):** sign in, track a brand, edit its competitors, see them on the dashboard with live events; and a second user getting "Brand not found" for someone else's brand.
- **CI:** `.github/workflows/drishti.yml` runs lint, API tests, the web build and the end-to-end tests on every change under `drishti-brand-intelligence/`.

## Known gaps and risks

- The Docker images and `docker compose up` have not been built yet, because the build machine had no Docker daemon. The Compose file passes `docker compose config`. CI covers the non-Docker path.
- There is no email provider yet. Outside production, codes are shown on screen. In production, sending a code fails without SMTP settings, and the API will not start without a strong secret.
- One user has one workspace. Inviting teammates and switching between workspaces come with agency mode.
- Sign-in rate limits are per email, not per IP. Add an IP limit at the load balancer before launch.
- Google sign-in has only been tested with a mocked token exchange. Test it once with a real Google Cloud client.

## Next: Phase 2 — public intelligence

Rank, price and review collection for Google, Amazon.in, Flipkart, Nykaa, Blinkit and Zepto through licensed data or compliant collection (entered in the source registry first), sentiment v1 for English, Hindi and Hinglish, the first demand index, and a real Brand Rank Index. These replace the `rankings`, `competitors` and `market` sections of the snapshot, whose response shape stays the same.
