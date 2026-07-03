# LeadFlow AI - Backend skeleton

This repository contains the backend and infrastructure skeleton for LeadFlow AI, built with Django, Django REST Framework, SimpleJWT, Celery, Redis, and PostgreSQL.

## Directory Structure

```
.
├── .env.example             # Example environment variables
├── docker-compose.yml       # Production-ready Docker Compose orchestration
└── backend/                 # Django Application root
    ├── Dockerfile           # Production-ready Docker build instructions
    ├── requirements.txt     # Python dependency configuration
    ├── manage.py            # Django management script
    ├── leadflow/            # Django configuration app (Settings, Celery, URLs)
    └── api/                 # LeadFlow AI core backend business logic app
```

## Setup & Running with Docker Compose

1. **Copy environment configuration:**
   ```bash
   cp .env.example .env
   ```

2. **Start the services:**
   ```bash
   docker compose up --build
   ```

This spins up four services:
- **db**: PostgreSQL database (port `5432`)
- **redis**: Redis message broker & cache (port `6379`)
- **web**: Django backend web server (port `8000`)
- **celery_worker**: Celery worker for processing asynchronous scraping and enrichment jobs

## Database Models

The core database models are fully defined in `backend/api/models.py`:
- **UserProfile**: Extends django standard user model to handle authentication, API keys, subscription plans, and available credits. Includes signals to automatically generate/sync profiles when standard users are created.
- **Lead**: Represents found prospects with confidence scoring, signals, email, company, and title enrichment details.
- **Subscription**: Holds Stripe Customer & Subscription details, status tracking, and credit balance limits.
- **CreditTransaction**: Keeps ledger records of credit additions and consumption per user.

## API Endpoints

- **Health Check**: `GET /api/health/` (verifies connection to Postgres and Redis, returns status)
- **JWT Tokens (Auth)**:
  - Obtain access/refresh tokens: `POST /api/token/`
  - Refresh token: `POST /api/token/refresh/`

## Development without Docker

If you want to run the Django server locally for rapid iteration:

1. **Create and activate virtual environment:**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure local DB & run migrations:**
   By default, if `DATABASE_URL` is not specified, Django falls back to a local SQLite file (`db.sqlite3`) for seamless bootstrapping.
   ```bash
   python manage.py migrate
   ```

4. **Run the server:**
   ```bash
   python manage.py runserver
   ```
