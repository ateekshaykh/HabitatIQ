# HabitatIQ — AI-Powered Livability Assessment Platform

<div align="center">

**Evaluate Indian cities for livability using AI-powered insights**

[Features](#features) · [Quick Start](#quick-start) · [API Reference](#api-reference) · [Architecture](#architecture)

</div>

---

## Features

- **Compare Locations** — Side-by-side comparison of 2-3 cities across 5 key parameters
- **Ask LiveWise AI** — Natural language chat interface for personalized recommendations
- **Livability Scoring** — Weighted scoring engine evaluating AQI, crime, literacy, temperature, and density
- **Explainable AI** — Every recommendation includes reasoning, strengths, weaknesses, and alternatives
- **15 Indian Cities** — Pre-seeded with realistic data for major metros and tier-2 cities
- **Dark Mode** — Premium glassmorphism UI with full dark mode support

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS 3, Chart.js |
| Backend | Django 4.2, Django REST Framework, Python 3.11 |
| Database | PostgreSQL 15 (Docker) / SQLite (local dev) |
| Infrastructure | Docker, Docker Compose, Nginx |

---

## Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone and start
git clone <repo-url> && cd HabitatIQ
cp .env.example .env
docker-compose up --build
```

The app will be available at:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000/api/
- **Full app via Nginx**: http://localhost:80

### Option 2: Local Development

**Backend:**
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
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

The frontend runs at http://localhost:5173 and proxies API requests to http://localhost:8000.

---

## API Reference

### List Cities
```
GET /api/cities/?search=pune
```

### City Details
```
GET /api/city/Pune/
```

### Compare Cities
```
POST /api/compare/
Content-Type: application/json

{
  "cities": ["Pune", "Bengaluru", "Nashik"]
}
```

### AI Chat
```
POST /api/ai/chat/
Content-Type: application/json

{
  "message": "Suggest a city for my family"
}
```

---

## Architecture

```
┌─────────────┐     ┌──────────────────────────────────────┐
│   React UI  │────▶│           Django API Layer            │
│  (Vite/TS)  │◀────│  (DRF Views + Serializers)           │
└─────────────┘     └─────────┬───────────┬────────────────┘
                              │           │
                    ┌─────────▼──┐  ┌─────▼──────────┐
                    │   Data     │  │   AI Agent     │
                    │  Service   │  │   Service      │
                    └─────┬──────┘  └──┬─────────────┘
                          │            │
                    ┌─────▼──────┐     │
                    │  Scoring   │◀────┘
                    │  Engine    │
                    └─────┬──────┘
                          │
                    ┌─────▼──────┐
                    │ PostgreSQL │
                    │  / SQLite  │
                    └────────────┘
```

### Scoring Weights
| Parameter | Weight |
|-----------|--------|
| AQI | 30% |
| Crime Rate | 25% |
| Literacy Rate | 20% |
| Temperature | 15% |
| Population Density | 10% |

---

## Seeded Cities

Mumbai · Pune · Nashik · Bengaluru · Delhi · Hyderabad · Chennai · Jaipur · Chandigarh · Ahmedabad · Indore · Kochi · Bhopal · Nagpur · Surat

---

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DJANGO_SECRET_KEY` | Django secret key (required unless debug) | — |
| `DJANGO_DEBUG` | Debug mode | `False` |
| `DJANGO_ALLOWED_HOSTS` | Allowed hosts (no `*` in production) | — |
| `CORS_ALLOWED_ORIGINS` | Allowed frontend origins in production | — |
| `POSTGRES_DB` | Database name | `habitatiq` |
| `POSTGRES_USER` | Database user | `postgres` |
| `POSTGRES_PASSWORD` | Database password | `postgres` |
| `OPENAI_API_KEY` | OpenAI API key (optional) | — |
| `AI_PROVIDER` | AI backend (`rule_based` or `openai`) | `rule_based` |

---

## License

MIT
