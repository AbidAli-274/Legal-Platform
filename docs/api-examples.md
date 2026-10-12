# API examples

Replace `localhost:8000` with your host.

## Log in

```bash
curl -X POST http://localhost:8000/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "your-password"}'
# {"token": "<token>", "email": "admin@example.com", "is_staff": true}
```

Send the token on later requests: `-H "Authorization: Token <token>"`.

## Public job search

```bash
curl "http://localhost:8000/jobs/api/job-details/?search=associate&city=london&ordering=-created_at"
curl "http://localhost:8000/jobs/api/job-details/statistics/"
curl "http://localhost:8000/jobs/api/job-details/?include_all_statuses=true"
```

## Admin endpoints

```bash
curl -H "Authorization: Token <token>" "http://localhost:8000/firms/api/firms/?status=completed"
curl -H "Authorization: Token <token>" "http://localhost:8000/jobs/api/job-links/?status=pending"
curl -X POST -H "Authorization: Token <token>" http://localhost:8000/weekly/trigger/
curl -X POST -H "Authorization: Token <token>" "http://localhost:8000/cleanup/force/?test_minutes=5"
```

## Health

```bash
curl http://localhost:8000/health/
```
