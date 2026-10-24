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
| Frontend | React 18, TypeScript, Vite 5, Tailwind CSS 3, React Router 6, TanStack Query 5, Chart.js |
| Backend | Python 3.11+, Django 5.2 LTS, Django REST Framework |
| Database | PostgreSQL 15 (Docker / production) or SQLite (local) |
| Data | [Open-Meteo](https://open-meteo.com/) (weather and AQI, no key needed), embedded Census/NCRB demographic data |
| AI | Built-in rule-based engine, or OpenAI (optional) |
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
| `POST` | `ai/chat/` | Body `{ "message": "..." }` (up to 500 characters). Returns the answer, recommendations and follow-ups |

Errors: `400` invalid input, `403` missing or expired token, `404` unknown city, `429` rate limited.

The chat endpoint is limited per client IP (`CHAT_THROTTLE_BURST`, default `20/min`; `CHAT_THROTTLE_DAILY`, default `300/day`) to bound abuse and OpenAI cost.

---

## Scoring

Each city is scored out of 100 from five parameters:

| Parameter | Max points | Bands |
|-----------|-----------:|-------|
| Air quality (AQI) | 30 | ≤50 → 30 · ≤100 → 25 · ≤150 → 18 · ≤200 → 10 · above → 0 |
| Safety (crimes per 100k) | 25 | <150 → 25 · ≤300 → 20 · ≤500 → 15 · ≤800 → 8 · above → 2 |
| Education (literacy %) | 20 | >90 → 20 · ≥80 → 17 · ≥70 → 13 · ≥60 → 8 · below → 2 |
| Climate (average °C) | 15 | 20–28 → 15 · 16–19 or 29–32 → 12 · 10–15 or 33–36 → 7 · else → 2 |
| Crowding (people per km²) | 10 | <2,000 → 10 · ≤5,000 → 9 · ≤10,000 → 7 · ≤20,000 → 4 · above → 2 |

The scoring rules live in `backend/services/scoring_engine.py`. Weights are fixed in code, not configured through environment variables.

### Data freshness

- Weather and AQI come from Open-Meteo and are refreshed when a city's data is older than `METRICS_REFRESH_THRESHOLD_HOURS` (default 1 hour). If Open-Meteo refuses and `AQI_API_KEY` (a free [WAQI](https://aqicn.org/data-platform/token/) token) is set, the nearest WAQI station is used instead. If every live request fails, the last known values are kept.
- Demographic figures (literacy, crime, density) come from an embedded dataset based on Census 2011 and NCRB data, and are stored on first request. When the embedded figures change in a new deploy, saved cities pick up the new values the next time they are loaded or refreshed.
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
   ├── AI agent service (rule-based, or OpenAI when configured)
   └── Scoring engine (used by the data service and the AI agent)
```

### Project structure

```
HabitatIQ/
├── backend/
│   ├── core/                  # Models, views, serializers, auth, throttles, tests
│   ├── services/              # data_service, scoring_engine, ai_agent, external_api_service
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
| `USE_POSTGRES` + `POSTGRES_*` | Use PostgreSQL instead of SQLite | SQLite |
| `CHAT_THROTTLE_BURST` / `CHAT_THROTTLE_DAILY` | Chat rate limits per IP | `20/min` / `300/day` |
| `ACCESS_CODE_THROTTLE` | Access-code attempts per IP | `10/min` |
| `THROTTLE_NUM_PROXIES` | Trusted reverse proxies in front of the API | `1` in production, `0` in debug |
| `METRICS_REFRESH_THRESHOLD_HOURS` | Live weather/AQI refresh interval | `1` |
| `EXTERNAL_API_TIMEOUT` | Open-Meteo request timeout (seconds) | `10` |

### Frontend (build time)

| Variable | Description |
|----------|-------------|
| `VITE_API_BASE_URL` | Backend API URL, e.g. `https://api.example.com/api`. Defaults to `/api` (the dev proxy) |
| `VITE_SITE_URL` | Public site URL, used for link-preview (Open Graph) tags. Falls back to Vercel's production domain |

---

## Deployment

[DEPLOYMENT.md](DEPLOYMENT.md) walks through Supabase (database), Render (backend) and Vercel (frontend), including the environment variables each needs.

---

## License

© 2026 HabitatIQ™. All rights reserved.
