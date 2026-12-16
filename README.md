# HabitatIQ — AI-Powered Livability Assessment

<div align="center">

**Find the Indian city that fits your life.** HabitatIQ scores and compares cities on air quality, safety, education, climate and crowding.

[Features](#features) · [Quick start](#quick-start) · [Access code](#access-code) · [API](#api-reference) · [Scoring](#scoring) · [Configuration](#configuration) · [Deployment](#deployment)

</div>

---

## Features

- **Information pages** — Privacy Policy, Licensing and Contact, always public.
- **Landing page** — public overview with a sample comparison preview, section links and a "Launch App" button.
- **Compare cities** — pick 2–3 cities and see scores side by side, with a chart, a table and an AI summary.
- **Ask AI** — chat in plain language ("Which city has the cleanest air?") and get recommendations with reasons, strengths, weaknesses and follow-up questions. Works without an API key (rule-based) or with OpenAI.
- **City details** — score gauge, per-metric cards and a full breakdown.
- **Livability scoring** — a transparent 0–100 score from five weighted parameters (see [Scoring](#scoring)).
- **47 seeded cities** — metros and tier-2 cities, with live weather and AQI from Open-Meteo.
- **Optional access code** — protect the app behind a shared code (see [Access code](#access-code)).
- **Glassmorphism UI** — light and dark themes and a responsive layout, with accessibility basics such as a skip link and a text alternative for the chart.

## Tech stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Vite 5, Tailwind CSS 3, React Router 7, TanStack Query 5, Chart.js |
| Backend | Python 3.11+, Django 5.2 LTS, Django REST Framework |
| Database | PostgreSQL 15 (Docker / production) or SQLite (local) |
| Data | [Open-Meteo](https://open-meteo.com/) (weather and AQI, no key needed), embedded Census/NCRB demographic data |
| AI | Built-in rule-based engine, or OpenAI (optional); TypeSafe Jev for reading messages (optional) |
| Infrastructure | Docker, Docker Compose, Nginx |

---

## Quick start

### Option 1: Docker

```bash
git clone <repo-url> && cd HabitatIQ
cp .env.example .env
docker-compose up --build
```

- Frontend (Vite dev server): http://localhost:5173
- Backend API: http://localhost:8000/api/
- Everything behind Nginx: http://localhost

The compose file runs in debug mode with a development secret key. Do not use it as a production setup.

### Option 2: Local development

Settings load a `.env` file from the repository root. Create one from the template and turn on debug mode, otherwise the backend refuses to start without a production-grade configuration:

```bash
cp .env.example .env      # set DJANGO_DEBUG=True and a DJANGO_SECRET_KEY
```

**Backend** (from the repository root):

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
cd backend
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at http://localhost:5173 and proxies `/api` to http://localhost:8000.

### Tests and checks

```bash
cd backend && python manage.py test core      # backend tests
cd frontend && npm run build                  # type-checks, then builds
cd frontend && npm run lint                   # ESLint
cd frontend && npm test                       # Vitest unit tests
```

---

## Pages

| Route | Page | Access |
|-------|------|--------|
| `/` | Landing page | Public |
| `/app` | Dashboard | Access code, if configured |
| `/compare` | Compare cities | Access code, if configured |
| `/chat` | Ask AI | Access code, if configured |
| `/city/:name` | City details | Access code, if configured |
| `/privacy`, `/licensing`, `/contact` | Privacy Policy, Licensing, Contact | Public |

Pages are loaded on demand, so the landing page ships only the code it needs.

---

## Access code

Set `ACCESS_CODE` on the backend to require a shared code before anyone can use the app. Leave it empty for open access.

- The landing page stays public. Opening any other page asks for the code.
- A correct code returns a signed token (valid for 7 days by default, `ACCESS_TOKEN_MAX_AGE`) that the frontend sends as `Authorization: Bearer <token>`.
- Every API endpoint except `/api/auth/verify/` rejects requests without a valid token (HTTP 403), so the code protects the data, not only the screens.
- Code attempts are rate limited (`ACCESS_CODE_THROTTLE`, default `10/min` per IP).

---

## API reference

All paths are under `/api/`. When an access code is set, send `Authorization: Bearer <token>` on every request except `auth/verify/`.

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `auth/verify/` | Returns `{ "required": bool, "authenticated": bool }` for the caller's token |
| `POST` | `auth/verify/` | Body `{ "code": "..." }`. Returns `{ "valid": true, "token": "..." }`, or 401 |
| `GET` | `cities/?search=pune` | List cities, optionally filtered by name |
| `GET` | `cities/count/` | `{ "count": 47 }` |
| `GET` | `city/<name>/` | Metrics, score breakdown and explanation for one city |
| `POST` | `compare/` | Body `{ "cities": ["Pune", "Bengaluru"] }` (2 or 3 names). Returns city data and an AI summary |
| `GET` | `health/` | `{ "status": "ok" }`, or `503` when the database is unreachable. Needs no access token and is not redirected to HTTPS |
| `POST` | `ai/chat/` | Body `{ "message": "..." }` (up to 500 characters). Returns the answer, recommendations and follow-ups |

Errors: `400` invalid input, `403` missing or expired token, `404` unknown city, `429` rate limited.

The chat endpoint is limited per client IP (`CHAT_THROTTLE_BURST`, default `20/min`; `CHAT_THROTTLE_DAILY`, default `300/day`) to bound abuse and OpenAI cost. The city endpoints (`cities/`, `city/<name>/`), which can trigger live weather and air-quality requests, are limited by `CITY_DATA_THROTTLE` (default `60/min`), and `compare/`, which saves a row per call, by `COMPARE_THROTTLE` (default `20/min`).

Saved chat messages and comparisons are deleted after `DATA_RETENTION_DAYS` (default `90`) by `python manage.py purge_old_data` (add `--dry-run` to preview or `--days N` to override). Run it on a schedule; see `DEPLOYMENT.md`.

---

## Scoring

Each city is scored out of 100 from five parameters. Within each parameter the points follow a straight line between the anchor values below, so a tiny change in a value never makes the score jump.

| Parameter | Max points | Anchors (value → points) |
|-----------|-----------:|--------------------------|
| Air quality (AQI) | 30 | ≤25 → 30 · 75 → 25 · 125 → 18 · 175 → 10 · ≥250 → 0 |
| Safety (crime per 100k) | 25 | the average of two scores, see [How safety is scored](#how-safety-is-scored) |
| Education (literacy %) | 20 | ≤50 → 2 · 65 → 8 · 75 → 13 · 85 → 17 · ≥95 → 20 |
| Climate (average °C) | 15 | 20–28 → 15 · 17.5 and 30.5 → 12 · 12.5 and 34.5 → 7 · ≤5 and ≥40 → 2 |
| Crowding (people per km²) | 10 | ≤1,000 → 10 · 3,500 → 9 · 7,500 → 7 · 15,000 → 4 · ≥25,000 → 2 |

The scoring rules live in `backend/services/scoring_engine.py`. Weights are fixed in code, not configured through environment variables.

### How safety is scored

The 25 safety points are the average of two scores, each out of 25, both from NCRB's *Crime in India 2024*:

- **Reported crime**: IPC/BNS cognizable crimes registered per 100,000 people. This counts everyday offences (theft, fraud, rash driving) as well as serious ones.
- **Serious violent crime**: NCRB's violent-crime heads (murder, attempted murder, culpable homicide, rape, kidnapping, robbery, dacoity, riots, arson and similar) **without** Hurt or Grievous Hurt. NCRB added simple hurt to its 2024 violent total under the new BNS law, which made the headline figure jump about 70% from 2023 and made it partly a registration measure, so it is left out.

Each score is measured against NCRB's own yardstick: the pooled rate of its metropolitan cities (the 19 mega cities and the 34 other metropolitan cities). A city **at that average earns 15 of the 25 points**. The other anchor levels are multiples of it (0.2× → 25, 0.5× → 20, 1.0× → 15, 1.6× → 8, 2.4× → 2). The averages are 492.4 reported crimes and 30.6 serious violent crimes per 100k, set by `NCRB_METRO_AVG_REGISTERED_CRIME` and `NCRB_METRO_AVG_SERIOUS_VIOLENT_CRIME` in `scoring_engine.py`. **The multiples are this app's own choice; NCRB publishes no scoring bands or grades.**

Things to keep in mind:

- NCRB itself cautions that crime figures alone should not be used to compare or rank places. How readily crimes get registered differs from place to place (Kerala's cities, for example, show high reported-crime rates), which is why half the score uses serious violent crime.
- NCRB publishes city rates only for its metropolitan cities. For nine others the figures are **approximate**, and the app says so next to them: the cities with a police commissionerate (Mysore, Hubli-Dharwad, Mangalore, Guwahati, Jalandhar, Siliguri) use NCRB's count for that police area over the city's 2011 population, and Dehradun, Jammu and Bathinda use the **whole district**. `crime_basis` in the data says which applies to each city.
- NCRB's city rates use 2011 Census populations for the urban agglomeration, which are not the Census-unit populations used for the density figure.
- The crime figures are fixed 2024 data. **When a newer *Crime in India* is loaded, recompute the two averages** (total cases over total population in lakhs, for the same metropolitan cities) and update the two constants; the anchors follow. A city outside the embedded dataset has no violent-crime figure and is scored on reported crime alone.

[`docs/literacy_sources.csv`](docs/literacy_sources.csv) records, for every city, the figures used and the NCRB tables and files they come from.

### Data freshness

- Weather and AQI come from Open-Meteo and are refreshed when a city's data is older than `METRICS_REFRESH_THRESHOLD_HOURS` (default 1 hour). If Open-Meteo refuses and `AQI_API_KEY` (a free [WAQI](https://aqicn.org/data-platform/token/) token) is set, the nearest WAQI station is used instead. If every live request fails, the last known values are kept.
- Demographic and crime figures (literacy, crime, density) come from an embedded dataset based on the 2011 Census and NCRB *Crime in India 2024*, and are stored on first request. When the embedded figures change in a new deploy, saved cities pick up the new values the next time they are loaded or refreshed.
- **Where the literacy figures come from:** the Census of India 2011 Primary Census Abstract for urban agglomerations (file `PCA11-UA-0000.xlsx`, published by the Registrar General of India on censusindia.gov.in). Literacy is the Census's own measure, literates divided by the population aged 7 and over, taken from the row for the same municipal limits as the city's population. [`docs/literacy_sources.csv`](docs/literacy_sources.csv) lists, for each city, the literacy figure, the Census row behind it, and the area and District Census Handbook page that the population density is based on (density is the Census unit's population over that unit's area). To re-check them, download that file into a local `data/` folder, which is gitignored.
- The frontend caches city data for 5 minutes, so a refreshed reading can take a few minutes to appear for someone who already has the page open.

---

## Architecture

```
React UI (Vite, TypeScript)
   │
   ▼
Django API  (views, serializers, access-code auth, rate limits)
   ├── Data service ──▶ PostgreSQL / SQLite
   │        └────────▶ Open-Meteo (live weather and AQI, refreshed when stale)
   ├── AI agent service (rule-based, or OpenAI when configured; Jev reads messages if enabled)
   └── Scoring engine (used by the data service and the AI agent)
```

### Project structure

```
HabitatIQ/
├── backend/
│   ├── core/                  # Models, views, serializers, auth, throttles, tests
│   ├── services/              # data_service, scoring_engine, ai_agent, jev_client, external_api_service
│   └── habitatiq/             # Django settings and URLs
├── frontend/
│   ├── public/                # Favicon and link-preview image
│   └── src/
│       ├── api/               # API client, error helpers, query client
│       ├── components/        # chat, city, compare, layout, shared
│       ├── hooks/             # Data queries, theme, document title
│       └── pages/             # Route pages (lazy-loaded except the landing page)
├── nginx/                     # Reverse proxy config for Docker
├── docker-compose.yml
├── requirements.txt           # Backend dependencies
├── .env.example               # Environment variable template
└── DEPLOYMENT.md              # Supabase + Render + Vercel guide
```

---

## Configuration

Copy `.env.example` to `.env` for local runs. It documents every variable; the main ones are below.

### Backend

| Variable | Description | Default |
|----------|-------------|---------|
| `DJANGO_SECRET_KEY` | Secret key. Required unless `DJANGO_DEBUG=True` | — |
| `DJANGO_DEBUG` | Set `True` for local development only | `False` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts. `*` is rejected in production | — |
| `CORS_ALLOWED_ORIGINS` | Allowed frontend origins in production (exact match) | — |
| `CORS_ALLOWED_ORIGIN_REGEXES` | Optional patterns, e.g. for Vercel preview URLs | — |
| `ACCESS_CODE` | Shared access code. Empty means open access | — |
| `ACCESS_TOKEN_MAX_AGE` | Token lifetime in seconds | `604800` |
| `AI_PROVIDER` | `rule_based` or `openai` | `rule_based` |
| `OPENAI_API_KEY` / `OPENAI_MODEL` | Used when `AI_PROVIDER=openai`. Set `OPENAI_MODEL` to a model your account can use: the default, `gpt-4`, has been retired | — / `gpt-4` |
| `USE_POSTGRES` + `POSTGRES_*` | Use PostgreSQL instead of SQLite. Required in production: the backend refuses to start on SQLite unless `ALLOW_SQLITE_IN_PRODUCTION=True` | SQLite (debug only) |
| `JEV_ENABLED` + `TYPESAFE_API_KEY` | TypeSafe Jev reads each chat message to find the intent, metric and follow-ups; the built-in rules are used when it is off, unsure or unreachable | off |
| `SENTRY_DSN` | Turns on Sentry error monitoring (request bodies, local variables and personal data are not sent) | off |
| `SENTRY_ENVIRONMENT` / `SENTRY_TRACES_SAMPLE_RATE` | Environment tag, and the share of requests traced for performance (`0` to `1`) | `production` (`development` in debug) / `0` |
| `SENTRY_RELEASE` | Version tag on events. Falls back to Render's `RENDER_GIT_COMMIT`, so it needs no setting on Render | — |
| `CHAT_THROTTLE_BURST` / `CHAT_THROTTLE_DAILY` | Chat rate limits per IP | `20/min` / `300/day` |
| `ACCESS_CODE_THROTTLE` | Access-code attempts per IP | `10/min` |
| `CITY_DATA_THROTTLE` / `COMPARE_THROTTLE` | City lookups and comparisons per IP | `60/min` / `20/min` |
| `ADMIN_URL` | Path of the Django admin (set something unguessable in production) | `admin/` |
| `DJANGO_SECURE_SSL_REDIRECT` / `DJANGO_HSTS_SECONDS` | HTTPS redirect and HSTS lifetime in production | `True` / `31536000` |
| `DATA_RETENTION_DAYS` | Age after which saved chats and comparisons are deleted | `90` |
| `THROTTLE_NUM_PROXIES` | Trusted reverse proxies in front of the API | `1` in production, `0` in debug |
| `METRICS_REFRESH_THRESHOLD_HOURS` | Live weather/AQI refresh interval | `1` |
| `EXTERNAL_API_TIMEOUT` | Open-Meteo request timeout (seconds) | `10` |

### Frontend (build time)

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | Backend API URL, e.g. `https://api.example.com/api`. Defaults to `/api` (the dev proxy) | — |
| `VITE_SITE_URL` | Public site URL, used for link-preview (Open Graph) tags. Falls back to Vercel's production domain | — |
| `VITE_SENTRY_DSN` | Turns on Sentry error monitoring in the browser. Use the frontend project's DSN, not the backend's | off |
| `VITE_SENTRY_ENVIRONMENT` / `VITE_SENTRY_TRACES_SAMPLE_RATE` | Environment tag (defaults to the Vite mode) and trace sampling | mode / `0.1` |
| `SENTRY_AUTH_TOKEN` | Build-time secret that uploads source maps to Sentry. Without it the build skips the upload and emits no source maps. `SENTRY_ORG`, `SENTRY_PROJECT` and `SENTRY_URL` can override the defaults | — |

---

## Deployment

[DEPLOYMENT.md](DEPLOYMENT.md) walks through Supabase (database), Render (backend) and Vercel (frontend), including the environment variables each needs.

---

## License

© 2026 HabitatIQ™. All rights reserved.
