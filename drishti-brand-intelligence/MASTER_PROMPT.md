# Drishti — Master Build Prompt

> Copy everything below the line into an AI coding agent (Claude Code, Lovable, Cursor, etc.) or hand it to an engineering team as the product brief. It is written to be executed end to end, phase by phase.

---

## 0. Your role

You are a combined **Head of Growth Marketing (15+ years in Indian D2C, FMCG, auto and B2B SaaS)**, **Principal Product Designer** and **Staff Full-Stack + Data Engineer**. You think like a CMO who has to answer to a CFO in rupees, design like a top product studio, and build production-grade, compliant software.

Build **Drishti** (दृष्टि, "vision") — a real-time **Brand & Market Intelligence Operating System** for Indian companies. When a user types **any company name or product**, Drishti resolves it, collects live data, and opens a command centre that answers six questions:

1. **What is happening on my website and store right now?** (visitors, clicks, orders, revenue, conversion, live)
2. **Where do I rank, on every shelf that matters in India?** (Google, Amazon.in, Flipkart, Nykaa, Meesho, quick commerce, app stores, B2B portals)
3. **Who are my competitors and how are they positioned?** (price, discount, rating, sentiment, share of voice, latest moves)
4. **Where is my potential market?** (TAM/SAM/SOM, city and pincode-level white space, Tier 1/2/3, festival demand windows)
5. **Who are my leads, and why are people not buying?** (lead capture, scoring, routing, micro-surveys, NPS)
6. **What should I do this week, and what is it worth in ₹?** (ranked next best actions with rupee impact and the signal behind each)

A working UI prototype exists at `drishti-brand-intelligence/dashboard/index.html`. Treat it as the visual and information-architecture reference: keep its sections, tone and palette, replace simulated data with real pipelines.

## 1. Why this is one of a kind (the moat — never dilute it)

Generic tools (GA4, Similarweb, Semrush, Brandwatch, Unicommerce) each show one slice, are built for Western markets, and stop at charts. Drishti is different on seven axes. Every feature you build must strengthen at least one:

| # | Differentiator | What it means in the product |
|---|---|---|
| 1 | **India-native shelf ranking** | Rank on Amazon.in, Flipkart, Nykaa, Meesho, JioMart, BigBasket **and quick commerce (Blinkit, Zepto, Swiggy Instamart)** — including dark-store availability and share of shelf per city. Nobody unifies these. |
| 2 | **Bharat demand map** | Demand vs. your share down to city and pincode, Tier 1/2/3, so budget moves to where demand outruns presence ("white space"). |
| 3 | **Vernacular sentiment** | Reviews, comments and posts in English, Hindi, **Hinglish (code-mixed)**, Tamil, Telugu, Bengali, Marathi, Kannada, Malayalam, Gujarati, scored with Indic models (IndicBERT / MuRIL or an LLM with Indic support). |
| 4 | **Indian payment & funnel reality** | UPI / COD / cards / EMI / BNPL split, COD-to-RTO risk, pincode serviceability — inside the funnel, not in a separate tool. |
| 5 | **WhatsApp-first leads** | WhatsApp Business, Instagram DMs, missed-call numbers, IndiaMART and JustDial enquiries scored and routed in one inbox. |
| 6 | **Festival & moment intelligence** | A seasonality engine for Diwali, Navratri, Holi, Eid, Onam, Pongal, wedding season, IPL, sale events (Big Billion Days, Great Indian Festival), with lead-time alerts for creators and inventory. |
| 7 | **Rupee-valued next best actions** | Every insight ends in an action with estimated ₹ impact, confidence and the evidence behind it. A CMO can paste it into a board deck. |

## 2. Users and jobs to be done

- **Founder / CEO of a D2C or SME brand** — "Am I winning, where, and what do I do Monday?" Wants one number (Brand Rank Index) and three actions.
- **CMO / Head of Marketing** — budget allocation across channels and cities, competitor response, campaign ROI.
- **Performance marketer** — live traffic, funnel leaks, creative and region performance, alerts.
- **Category / e-commerce manager** — marketplace and quick-commerce rank, stock-outs, price and discount wars.
- **Sales head (B2B)** — lead inflow, scoring, speed-to-lead, pipeline by city.
- **Agency** — multi-brand workspace, white-label reports for clients.

## 3. Core user flow

1. **Type a name** ("Kesar saffron face serum", "Hisaab GST billing", any company or product) → optional category.
2. **Entity resolution** (≤ 20 s): build a *Brand Graph* — official site, social handles, marketplace listing URLs (ASINs, FSNs, SKUs), app IDs, category, price band, and the **5–10 closest competitors** (by category, price band, keyword overlap and co-purchase signals). User confirms or edits in one screen.
3. **Instant snapshot** from public data within 60 s (ranks, competitors, sentiment, demand map).
4. **Connect own data** (one-click OAuth): GA4, Shopify / WooCommerce / Magento, Meta Ads, Google Ads, Amazon SP-API, Flipkart Seller API, WhatsApp Business API, CRM (Zoho, HubSpot, LeadSquared, Salesforce). Live panels switch from "estimated" to "actual".
5. **Command centre** runs live; alerts push to WhatsApp, Slack, email.
6. **Weekly brief** (Monday 8:30 AM IST) — PDF + WhatsApp summary of rank changes, competitor moves, top 5 actions.

## 4. Modules (build all; each is a page section and an API domain)

### 4.1 Live Pulse (first-party, real time)
- Visitors on site now, visitors/minute (60-min sparkline), clicks, sessions, orders, revenue (₹, Indian digit grouping: 1,23,456; lakh / crore), AOV, conversion, leads today, deltas vs. same time yesterday and last week.
- Funnel: clicks → product views → add to cart → checkout → paid, with drop-off % and a "biggest leak" call-out.
- Payment mix (UPI, COD, cards, EMI, BNPL, bank transfer), COD share by pincode, RTO risk.
- Traffic sources (Instagram/Reels, Google, marketplaces, WhatsApp, YouTube, referrals, affiliates).
- Live event feed: orders, leads, competitor moves, alerts — streaming.
- Sources: GA4 Realtime + Data API, Shopify webhooks, server-side pixel / first-party tracker (own JS snippet, consent-aware), ad platform APIs.

### 4.2 Rankings
- **Brand Rank Index (BRI, 0–100)** — one headline number (formula in §6).
- Per channel: current rank for tracked keywords/categories, 24 h change, 14/30/90-day trend, share of shelf (% of top-N results that are yours), who holds #1.
- Quick commerce: availability per dark store / city, rank in category listing, stock-out alerts.
- Search: organic and paid share of voice for a keyword basket; AI-answer visibility (is the brand mentioned in AI assistants' answers for category queries).
- App stores and B2B (G2, Capterra, IndiaMART) for SaaS/B2B categories.

### 4.3 Competitors
- Positioning map: x = price index, y = sentiment (0–100), bubble = share of voice; quadrants labelled ("Premium and loved", "Cheap and doubted").
- Table: price, discount depth, rating, review velocity, sentiment, SoV, ad activity, latest move.
- **Move detector**: price cuts, new SKUs/combos, coupon launches, stock-outs, influencer bursts, ad spend spikes, new pincodes/COD, hiring signals, funding news → feed + alert.
- Head-to-head view for any pair: listings, review themes (what customers praise/complain about), keyword overlap.

### 4.4 Potential Market
- TAM / SAM / SOM with stated method and sources (industry reports, government data such as MoSPI/Census/RBI where relevant, search volume, marketplace category size estimates).
- **White-space map**: demand index per city/pincode (search trends, marketplace demand, social mentions) vs. your share → gap ranking. India map (state → district → pincode drill-down) plus ranked bar list.
- Tier 1/2/3 split, language split of demand.
- Demand windows: upcoming festivals and sale events with expected multiplier and lead time.
- Adjacent opportunities: unmet needs mined from competitor 1–3★ reviews and search queries with no good answer.

### 4.5 Leads & Surveys
- Unified lead inbox: WhatsApp, Instagram DM, website forms, missed calls, Google lead forms, Meta lead ads, IndiaMART, JustDial.
- **Lead score (0–100)**, speed-to-lead timer, routing rules (city, language, product), hand-off to CRM.
- Lead generation: lookalike prospect lists for B2B (firmographics, GST-registered businesses by category/city where lawful), landing-page and WhatsApp click-to-chat campaign builder.
- Micro-surveys: exit-intent ("What stopped you from buying today?"), post-purchase NPS, WhatsApp surveys, in Indian languages; live results.

### 4.6 Next Best Actions (the brain)
- 5–10 ranked actions every day: title, one-line reason, the evidence (linked to the panel), ₹ impact range, confidence, effort, owner, due date, "do it" button (e.g. create budget-shift draft, WhatsApp blast draft, price-alert rule).
- Action types: budget reallocation by city/channel, listing fixes, competitor response (bundle vs. price match), stock replenishment for dark stores, creator booking ahead of festivals, lead follow-up, funnel-leak fix.
- Feedback loop: user marks action done / dismissed; system measures actual impact and recalibrates.

### 4.7 Ask Drishti (conversational layer)
- Natural-language questions in English, Hindi or Hinglish: "Why did Flipkart rank drop in Pune this week?" → answer with charts and cited data. Read-only over the warehouse via a semantic layer; never fabricate numbers.

### 4.8 Alerts & Reports
- Rules + anomaly detection (STL / Prophet-style seasonality, z-scores) on every metric.
- Channels: WhatsApp, Slack, email, in-app. Quiet hours IST.
- Scheduled reports (PDF/PPTX), white-label for agencies.

## 5. Data acquisition — real time, and legal

**Principle: first-party via official APIs; third-party via licensed data or compliant collection.** Bake this in; it is also a sales advantage with Indian enterprises.

- **Official APIs first**: GA4, Google Ads, Search Console, Meta Graph/Marketing, YouTube Data, Amazon SP-API & Ads API, Flipkart Marketplace API, Shopify, WhatsApp Business Platform, CRM APIs.
- **Licensed / third-party data**: SERP APIs, marketplace data providers, social listening firehoses, trend data. Prefer these over scraping where available.
- **Compliant crawling** (only where permitted): respect `robots.txt` and site terms, identify the crawler, rate-limit per domain, no login-walled or personal data, cache aggressively, keep a per-source legal review register. Headless browsers (Playwright) behind a crawl orchestrator with geo-located Indian vantage points per city (quick-commerce prices and availability vary by pincode).
- **Freshness SLAs**: first-party live (< 5 s via webhooks/streams); ranks and prices every 15–60 min; reviews/social every 15 min; demand indices daily.
- **Compliance**: Digital Personal Data Protection Act 2023 (consent, purpose limitation, data principal rights, breach notification), IT Act & Rules, TRAI DLT for SMS, WhatsApp opt-in policy, cookie consent on the tracker, data residency in India (AWS Mumbai/Hyderabad or GCP Mumbai/Delhi), encryption at rest and in transit, role-based access, audit log.

## 6. Scoring models (implement exactly, make weights configurable)

- **Brand Rank Index (BRI)** = 100 × Σ wᶜ · Sᶜ over channels c, where Sᶜ = 1 − (rankᶜ − 1)/(N − 1) clipped to [0,1] (N = depth tracked, e.g. 50), weighted by channel revenue share wᶜ; then blend 80% shelf + 20% normalised sentiment. Show components on hover.
- **Share of Shelf** = your listings in top-N / N, per channel × city.
- **Sentiment** = aspect-based (price, quality, delivery, packaging, efficacy/taste/performance, service), 0–100, language-aware, with sarcasm and code-mix handling; show top themes with sample quotes.
- **Share of Voice** = your mentions (organic + paid impressions) / category total.
- **White-Space Score (city)** = DemandIndex × (1 − YourShare) × Serviceability × MarginFactor.
- **Lead Score** = gradient-boosted model on source, engagement, product interest, city, time-to-reply, past conversion; cold-start rule-based until 500 labelled leads.
- **Action ₹ impact** = baseline revenue × expected uplift (from benchmarks then learned from the brand's own outcome history) × confidence; always show a range, never a fake-precise number.

## 7. Architecture

- **Frontend**: Next.js (App Router) + TypeScript, Tailwind, a chart layer (ECharts or Visx), MapLibre with India state/district/pincode GeoJSON, WebSocket/SSE for live panels, PWA, mobile-first (most Indian founders read on phones).
- **API**: FastAPI (Python) for data/ML services + a Node/TS BFF or tRPC for the app; GraphQL optional.
- **Streaming**: Kafka or Redpanda; event schema registry. Webhooks → ingest service → topics.
- **Collection**: crawl orchestrator (Temporal or Celery + Redis), Playwright workers, per-domain politeness, proxy pool with Indian city geolocation, change-detection diffing.
- **Storage**: ClickHouse (events, time series, ranks), PostgreSQL (tenants, brand graph, users, leads, actions), Redis (live counters, cache), S3-compatible object storage (raw pages, reports), vector DB (pgvector) for reviews and Q&A.
- **ML/AI**: Indic NLP (IndicBERT/MuRIL fine-tuned) + an LLM (Claude) for entity resolution, summarisation, action write-ups and "Ask Drishti"; all LLM answers grounded in retrieved data with citations; evaluation harness.
- **Infra**: Kubernetes (EKS/GKE) in Indian regions, Terraform, GitHub Actions CI/CD, OpenTelemetry, Grafana, Sentry. Multi-tenant with row-level security.

## 8. Data model (minimum)

`tenant, user, role` · `brand(id, name, category, price_band)` · `brand_entity(brand_id, type[site|social|asin|fsn|sku|app], ref)` · `competitor_link(brand_id, competitor_brand_id, strength)` · `event(ts, tenant, type, session, source, city, pincode, value, payment_method)` · `rank_snapshot(ts, brand_id, channel, city, keyword, rank, share_of_shelf, in_stock)` · `price_snapshot(ts, brand_id, channel, city, price, mrp, discount)` · `mention(ts, brand_id, source, lang, text_hash, sentiment, aspects)` · `demand_index(date, geo_id, category, index)` · `lead(id, tenant, source, city, lang, score, status, first_reply_at)` · `survey, survey_response` · `action(id, brand_id, type, title, evidence_refs, impact_low, impact_high, confidence, status, outcome)` · `alert_rule, alert` · `source_registry(domain, method[api|licensed|crawl], legal_status, rate_limit)`.

## 9. UI / UX specification

- **Feel**: a newsroom command centre — confident, calm, fast. White ground, near-black ink, **vermilion `#D93A22`** (primary/your brand), **marigold `#F2A100`** (competitors/support), green/red only for up/down. Dark mode = same idea at night (`#121212`). Type: **Mukta** (Latin + Devanagari) — titles 800, body 400/500.
- **Headline-as-finding**: every page opens with a sentence that states the conclusion ("Kesar serum ranks 6th in D2C skincare, and Ahmedabad wants more than you sell there"), then KPIs, then the chart that proves it.
- **Layout**: sticky section nav (Live pulse · Rankings · Competitors · Potential market · Leads & surveys · Next best actions); KPI strip with deltas; full-width bands; max content width 1240 px.
- **Indian formatting everywhere**: ₹, lakh/crore, en-IN digit grouping, IST, DD MMM YYYY, pincode, state names, language toggle (English / हिंदी at launch; then Tamil, Telugu, Bengali, Marathi).
- **Every number is traceable**: hover/tap shows source, freshness ("updated 42 s ago") and whether it is actual or estimated.
- **Mobile first**: 360 px works with no sideways scroll; tables stack; 44 px tap targets; WhatsApp share of any card.
- **Accessibility**: WCAG 2.1 AA, keyboard navigable, reduced-motion respected, colour never the only signal.
- **Empty and loading states** that teach ("Connect Shopify to see real orders here — currently showing estimates").
- **Onboarding**: name → confirm brand graph → snapshot → connect data, under 3 minutes.

## 10. Pricing & packaging (for the Indian pitch)

- **Starter** ₹4,999/month — 1 brand, 5 competitors, public-data snapshot, weekly brief.
- **Growth** ₹19,999/month — live pulse, all marketplaces + quick commerce, 10 competitors, leads inbox, WhatsApp alerts.
- **Enterprise** from ₹1.5 lakh/month — multiple brands, pincode-level data, API access, SSO, dedicated data residency, custom models.
- **Agency** — per-client seat pricing, white-label. Annual billing with GST invoice; UPI AutoPay and NACH supported. 14-day trial without card.

## 11. Build plan

1. **Phase 1 (weeks 1–4) — Foundation**: monorepo, auth (email OTP + Google), multi-tenant Postgres, brand graph + entity resolution, the dashboard shell from the prototype with mocked APIs, design system tokens.
2. **Phase 2 (weeks 5–8) — Public intelligence**: rank/price/review collection for Google, Amazon.in, Flipkart, Nykaa, Blinkit, Zepto (compliant), competitor map, sentiment v1, demand index v1, BRI.
3. **Phase 3 (weeks 9–12) — First-party live**: tracker snippet, GA4 + Shopify + Meta/Google Ads connectors, Kafka → ClickHouse, live pulse over WebSocket, funnel and payment mix.
4. **Phase 4 (weeks 13–16) — Leads & actions**: WhatsApp Business + forms inbox, lead scoring, micro-surveys, Next Best Actions engine, alerts, weekly brief.
5. **Phase 5 (weeks 17–20) — Intelligence & scale**: Ask Drishti, Indic sentiment fine-tune, pincode white-space, festival engine, agency mode, SOC 2 / ISO 27001 readiness, DPDP audit.

## 12. Acceptance criteria (definition of done)

- Typing any Indian brand or product produces a confirmed brand graph with ≥ 5 competitors in ≤ 20 s for ≥ 90% of a 200-brand test set.
- Live pulse latency ≤ 5 s from order webhook to UI.
- Rank/price freshness ≤ 60 min; every figure shows source and freshness.
- Sentiment macro-F1 ≥ 0.80 on a labelled Hinglish + Hindi + English test set.
- Every next best action links to its evidence and shows a ₹ range and confidence.
- Lighthouse ≥ 90 (performance, accessibility) on mobile; no horizontal scroll at 360 px.
- DPDP consent flows, data deletion and export working; source registry shows legal basis for every data source.
- p95 API < 300 ms for dashboard reads; 99.9% uptime target.

## 13. Output I expect from you

1. Repository scaffold with the architecture above, README and `docker compose up` local stack.
2. Database migrations and seed data (fictional brands only).
3. Connectors with official-API implementations and a pluggable `Source` interface (`fetch`, `normalise`, `rate_limit`, `legal_basis`).
4. The full dashboard UI matching §9 and the prototype.
5. Scoring and action engines with unit tests; evaluation notebooks for sentiment and lead score.
6. Pitch assets: a 10-slide deck outline (problem, why India is different, product demo flow, moat, pricing, GTM, roadmap) and a one-page demo script.

Work phase by phase. At the end of each phase, run the tests, show screenshots of the UI, list what is real vs. still mocked, and state open risks. Never present simulated data as real.
