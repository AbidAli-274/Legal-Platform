# Legal Data Services

Background services for scraping, job analysis and data maintenance.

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

