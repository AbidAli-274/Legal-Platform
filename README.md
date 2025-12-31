# Legal Data Services

A Django + Celery backend that scrapes law-firm websites for job postings and
attorney profiles, stores them, and serves them through a documented REST API.

## What it does

- Finds each firm's careers page, job listing pages and individual job links.
- Analyses every job into title, seniority, practice area and city.
- Collects attorney cards and profile pages for each firm.
- Serves public job data and admin-only management endpoints over REST.
- Runs weekly and monthly maintenance through Celery beat.

## Project layout

| Path | Purpose |
| --- | --- |
| `accounts/` | Email-based user model and token login |
| `firms/` | Firms, fetched sources and cookie banner records, plus their API |
| `jobs/` | Career links, listing pages, job links, job details, plus their API |
| `attorneys/` | Attorney pages and containers |
| `crm/` | Companies, contacts, deals and activities (see `docs/crm.md`) |
| `services/` | Celery tasks, scrapers, scheduler endpoints, health check |
| `test_raw_scrappers/` | Standalone extractor scripts the attorney service builds on |
| `frontend/` | React single-page app (see `frontend/README.md`) |
| `tests/` | pytest suite |

## Getting started

```bash
python3.12 -m venv venv && source venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env            # then fill in the values
DB_ENGINE=sqlite python manage.py migrate
DB_ENGINE=sqlite python manage.py createsuperuser
DB_ENGINE=sqlite python manage.py runserver
```

Run the tests with `pytest`, and format with `black .`.
The web UI lives in `frontend/`: `make frontend-install && make frontend-dev` opens it on http://localhost:5173.
With Docker: `docker compose up --build`.

## Configuration

Every setting comes from an environment variable, listed in `.env.example`.
No secret is stored in the repository. `OPENAI_API_KEY` is required by the
scrapers that call an LLM.

## API

- Swagger UI: `/swagger/`, ReDoc: `/redoc/`
- Authenticate with `POST /auth/login/`, then send `Authorization: Token <token>`.
- Job details are public: `GET /jobs/api/job-details/` (successful jobs by default; add `include_all_statuses=true` for the rest).
- Everything else under `/firms/api/` and `/jobs/api/` needs a staff user.
- Health check: `GET /health/`.

More detail: `API_DOCUMENTATION.md`, `firms/README_API.md`, `jobs/README_API.md`.

---

## 🗑️ Data Cleanup Scheduler

NavForward includes an automated cleanup scheduler that removes old job data to maintain optimal database performance.

### Features

- **Automatic Cleanup:** Runs monthly on the 1st day at 3 AM
- **Selective Deletion:** Only removes JobDetail and JobLink records older than 2 months
- **Data Preservation:** Keeps JobListingPage and CareerLink records intact
- **Manual Control:** API endpoints for manual triggering and status monitoring
- **Test Mode:** Custom timeframe testing for development

### API Endpoints

#### Production Cleanup
```bash
# Trigger cleanup (deletes records older than 2 months)
curl -X POST http://localhost:8000/cleanup/trigger/

# Check cleanup status and statistics
curl -X GET http://localhost:8000/cleanup/status/
```

#### Test Mode (Development)
```bash
# Instant/Force cleanup with custom timeframe (defaults to 1 minute)
curl -X POST http://localhost:8000/cleanup/force/

# Test cleanup with specific timeframe
curl -X POST "http://localhost:8000/cleanup/force/?test_minutes=5"
```

### Management Commands

```bash
# Manual cleanup via Django command
python manage.py cleanup_old_jobs

# Or with Docker
docker-compose exec backend python manage.py cleanup_old_jobs
```

### Celery Beat Schedule

The cleanup automatically runs on the following schedule:
- **Frequency:** Monthly
- **Time:** 1st day of each month at 3:00 AM
- **Task:** `services.tasks.cleanup_old_jobs`

### Swagger Documentation

All cleanup endpoints are documented in the API:
- **Swagger UI:** [http://localhost:8000/swagger/](http://localhost:8000/swagger/)
- **Tag:** "Cleanup Management"

---

## 🔄 Weekly Services Scheduler

NavForward includes a comprehensive weekly services scheduler that automates job link extraction and job detail analysis across all firms.

### Features

- **Automatic Processing:** Runs weekly to extract job links and analyze job details
- **Full Pipeline:** Includes job link extraction from job listing pages and detailed analysis
- **Status Tracking:** Comprehensive run tracking with statistics and error monitoring
- **Manual Control:** API endpoints for manual triggering and status monitoring
- **Force Mode:** Bypass normal scheduling checks for immediate execution

### API Endpoints

#### Production Operations
```bash
# Trigger weekly services (job link extraction + analysis)
curl -X POST http://localhost:8000/weekly/trigger/

# Check weekly services status and statistics
curl -X GET http://localhost:8000/weekly/status/
```

#### Force Mode (Development)
```bash
# Force weekly services to run immediately (bypasses normal checks)
curl -X POST http://localhost:8000/weekly/force/
```

### Service Pipeline

The weekly services run the following pipeline:
1. **Job Link Extraction:** Extracts job links from all job listing pages
2. **Job Detail Analysis:** Analyzes extracted job links for practice areas, seniority levels, and cities
3. **Status Tracking:** Records processing statistics and error counts
4. **Run Management:** Creates service run records for tracking and monitoring

### Celery Beat Schedule

The weekly services automatically run on the following schedule:
- **Frequency:** Weekly
- **Time:** Every Sunday at 2:00 AM
- **Task:** `services.tasks.run_weekly_services`

### Swagger Documentation

All weekly services endpoints are documented in the API:
- **Swagger UI:** [http://localhost:8000/swagger/](http://localhost:8000/swagger/)
- **Tag:** "Weekly Services"

---


## Troubleshooting

- **`DJANGO_SECRET_KEY must be set`**: you set `DJANGO_ENV=production` without a real secret key.
- **Database connection errors locally**: use `DB_ENGINE=sqlite`, or start Postgres with `docker compose up db`.
- **Scrapers cannot find Chrome**: install Chromium and its driver, or run through Docker, which includes them.
- **429 responses**: the API throttles requests; raise `THROTTLE_ANON` or `THROTTLE_USER`.
- **A weekly run never starts**: a previous run may be stuck. Run `python manage.py reset_stuck_runs`.
