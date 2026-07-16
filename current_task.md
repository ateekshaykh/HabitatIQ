# HabitatIQ - Project Context

## Overview
**HabitatIQ** is an AI-powered platform that helps users discover the best cities to live in India. It analyzes multiple livability factors to provide personalized city recommendations based on family needs or preferences.

## What We Do
We aggregate and analyze real-time data from multiple sources to evaluate cities across key livability parameters:
- **Air Quality Index (AQI)** - Real-time air quality data from Open-Meteo
- **Safety** - Crime rates based on official NCRB data
- **Education** - Literacy rates from Census data
- **Climate** - Temperature and weather conditions
- **Population Density** - Urban crowding metrics

## How It Works

### 1. Ask About Your Preferences
Tell us what you're looking for:
- "Suggest a city for my family"
- "Which city has the cleanest air?"
- "Best cities for retirees"
- "Compare Mumbai vs Bangalore"

### 2. AI Analysis
Our system processes your request:
- **Rule-based mode**: Uses built-in scoring algorithm (no API key needed)
- **OpenAI mode**: Uses GPT-4 for smarter, more contextual responses

### 3. Get Personalized Recommendations
Receive detailed city recommendations with:
- Overall livability score (0-100)
- Breakdown of each metric
- Strengths and weaknesses
- AI-generated explanation

### 4. Compare & Decide
Use the Compare page to view cities side-by-side with charts.

## Technology Stack

### Backend
- **Django 5.x** with Django REST Framework
- **PostgreSQL** (production) / SQLite (development)
- **Python 3.x**

### Frontend
- **React 18** with TypeScript
- **Vite** for build tooling
- **Tailwind CSS** for styling
- **React Router** for navigation
- **React Chart.js** for data visualization

### External APIs
- **Open-Meteo** - Free weather and AQI data (no API key required)
- **OpenAI** (optional) - GPT-4 for enhanced AI responses

## Project Structure
```
HabitatIQ/
├── backend/
│   ├── core/              # Django app with models, views, serializers
│   ├── services/          # Business logic
│   │   ├── ai_agent.py    # AI response generation
│   │   ├── data_service.py # City data management
│   │   ├── scoring_engine.py # Livability scoring algorithm
│   │   └── external_api_service.py # API integrations
│   └── habitatiq/         # Django project settings
├── frontend/
│   ├── src/
│   │   ├── api/          # API client
│   │   ├── components/   # React components
│   │   │   ├── chat/     # Chat UI
│   │   │   ├── city/     # City detail components
│   │   │   ├── compare/  # Comparison components
│   │   │   ├── layout/   # Navbar, Footer
│   │   │   └── shared/   # Reusable components
│   │   ├── hooks/        # Custom React hooks
│   │   └── pages/        # Route pages
│   └── dist/             # Built frontend
├── docker-compose.yml    # Docker orchestration
└── .env.example          # Environment variables template
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DJANGO_SECRET_KEY` | Yes | Django secret key for security |
| `DJANGO_DEBUG` | Yes | Set to `True` for development |
| `DJANGO_ALLOWED_HOSTS` | Yes | Comma-separated allowed hosts |
| `AI_PROVIDER` | No | `rule_based` (default) or `openai` |
| `OPENAI_API_KEY` | Only if using OpenAI | Your OpenAI API key |
| `POSTGRES_*` | No | PostgreSQL config for production |

See `.env.example` for all available options.

## Running the Project

### Development
```bash
# Backend
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver

# Frontend
cd frontend
npm install
npm run dev
```

### Docker
```bash
docker-compose up --build
```

## Scoring Algorithm

Cities are scored out of 100 based on weighted metrics:

| Parameter | Weight | Max Points | Best Score Criteria |
|-----------|--------|------------|---------------------|
| Air Quality Index | 30% | 30 | AQI 0-50 |
| Crime Rate | 25% | 25 | <150 per 100k |
| Literacy Rate | 20% | 20 | >90% |
| Temperature | 15% | 15 | 20-28°C |
| Population Density | 10% | 10 | <2000/km² |

## Data Sources
- **Weather & AQI**: Open-Meteo API (live, refreshed hourly)
- **Demographics**: Embedded dataset based on Census 2011 and NCRB data

## Features

### Chat Interface
- Natural language city recommendations
- Structured response cards with scores
- Follow-up question suggestions
- Loading animations

### City Details
- Interactive score gauge
- Individual metric cards with progress bars
- Detailed score breakdown

### Comparison Tool
- Multi-city selection (2-3 cities)
- Side-by-side metric comparison
- Visual charts

### UI/UX
- Glassmorphism design
- Dark/Light theme toggle
- Responsive layout
- Smooth animations

## License
© 2026 HabitatIQ™ - All Rights Reserved