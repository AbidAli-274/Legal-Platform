# Curl Commands for Job Details API

## Base URL
```
http://localhost:8000/jobs/api/job-details/
```

## Important Note
**By default, the API only returns job details with "Success" status (completed jobs).**
To get all job details regardless of status, use `include_all_statuses=true`.

## 1. Get All Job Details (Basic)

### Get first page of all completed jobs (default behavior)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/" \
  -H "Content-Type: application/json"
```

### Get all completed jobs with custom page size
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?page_size=50" \
  -H "Content-Type: application/json"
```

### Get ALL job details (including failed/error jobs)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?include_all_statuses=true" \
  -H "Content-Type: application/json"
```

### Get specific page of completed jobs
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?page=2" \
  -H "Content-Type: application/json"
```

## 2. Filtering Examples

### Filter completed jobs by firm name
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?firm_name=Smith" \
  -H "Content-Type: application/json"
```

### Filter completed jobs by practice area
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?practice_area=corporate" \
  -H "Content-Type: application/json"
```

### Filter completed jobs by seniority level
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?seniority_level=associate" \
  -H "Content-Type: application/json"
```

### Filter completed jobs by city
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?city=New York" \
  -H "Content-Type: application/json"
```

### Filter by status (only works with include_all_statuses=true)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?include_all_statuses=true&status=Error" \
  -H "Content-Type: application/json"
```

### Filter by date range (completed jobs only)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?created_at_after=2024-01-01&created_at_before=2024-01-31" \
  -H "Content-Type: application/json"
```

## 3. Combined Filters

### Multiple filters on completed jobs
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?practice_area=corporate&city=New York&seniority_level=associate" \
  -H "Content-Type: application/json"
```

### Filters with pagination (completed jobs)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?practice_area=litigation&page=1&page_size=25" \
  -H "Content-Type: application/json"
```

### Get all failed jobs
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?include_all_statuses=true&status=Error" \
  -H "Content-Type: application/json"
```

## 4. Get Single Job Detail

### Get job by ID (works for any status)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/1/" \
  -H "Content-Type: application/json"
```

### Get job by ID (replace 1 with actual ID)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/123/" \
  -H "Content-Type: application/json"
```

## 5. Get Job Details Grouped by Firm

### Get all completed jobs grouped by firm
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/by_firm/" \
  -H "Content-Type: application/json"
```

### Get all jobs (any status) grouped by firm
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/by_firm/?include_all_statuses=true" \
  -H "Content-Type: application/json"
```

### Get completed jobs for specific firm
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/by_firm/?firm_id=1" \
  -H "Content-Type: application/json"
```

## 6. Get Statistics

### Get statistics for completed jobs only
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/statistics/" \
  -H "Content-Type: application/json"
```

### Get statistics for all jobs (any status)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/statistics/?include_all_statuses=true" \
  -H "Content-Type: application/json"
```

## 7. Advanced Examples

### Get all completed corporate law jobs in New York with pagination
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?practice_area=corporate&city=New York&page=1&page_size=30" \
  -H "Content-Type: application/json"
```

### Get all associate level jobs from last month (completed only)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?seniority_level=associate&created_at_after=2024-01-01&created_at_before=2024-01-31&page_size=50" \
  -H "Content-Type: application/json"
```

### Get all successful job extractions only (explicit)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?status=Success&include_all_statuses=true&page_size=100" \
  -H "Content-Type: application/json"
```

### Get all failed job extractions
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?include_all_statuses=true&status=Error&page_size=100" \
  -H "Content-Type: application/json"
```

## 8. Pretty Print JSON Responses

### Add jq for formatted output (if installed)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/" \
  -H "Content-Type: application/json" | jq '.'
```

### Without jq (basic formatting)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/" \
  -H "Content-Type: application/json" | python -m json.tool
```

## 9. Save Response to File

### Save all completed jobs to a file
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?page_size=100" \
  -H "Content-Type: application/json" > completed_jobs.json
```

### Save all jobs (any status) to a file
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?include_all_statuses=true&page_size=100" \
  -H "Content-Type: application/json" > all_jobs.json
```

### Save filtered completed results to file
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?practice_area=corporate&city=New York" \
  -H "Content-Type: application/json" > corporate_ny_jobs.json
```

## 10. Error Handling Examples

### Test with invalid ID
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/99999/" \
  -H "Content-Type: application/json"
```

### Test with invalid filter
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?invalid_filter=value" \
  -H "Content-Type: application/json"
```

## 11. Quick Test Commands

### Test if API is working (completed jobs)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/" \
  -H "Content-Type: application/json" \
  -w "\nHTTP Status: %{http_code}\nResponse Time: %{time_total}s\n"
```

### Get total count of completed jobs only
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/" \
  -H "Content-Type: application/json" | jq '.count'
```

### Get total count of all jobs (any status)
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/?include_all_statuses=true" \
  -H "Content-Type: application/json" | jq '.count'
```

### Get first completed job details only
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/" \
  -H "Content-Type: application/json" | jq '.results[0]'
```

## 12. Environment Variables (for different environments)

### Development
```bash
export API_BASE_URL="http://localhost:8000"
curl -X GET "$API_BASE_URL/jobs/api/job-details/" \
  -H "Content-Type: application/json"
```

### Production (replace with your domain)
```bash
export API_BASE_URL="https://yourdomain.com"
curl -X GET "$API_BASE_URL/jobs/api/job-details/" \
  -H "Content-Type: application/json"
```

## 13. Authentication (if added later)

### With Bearer token
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### With API key
```bash
curl -X GET "http://localhost:8000/jobs/api/job-details/" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_API_KEY_HERE"
```

## Usage Tips

1. **Default Behavior**: The API only returns job details with "Success" status by default
2. **Include All Statuses**: Use `include_all_statuses=true` to get jobs with any status
3. **Status Filtering**: Status filtering only works when `include_all_statuses=true`
4. **URL Encoding**: For spaces in filter values, use URL encoding:
   ```bash
   curl -X GET "http://localhost:8000/jobs/api/job-details/?city=New%20York"
   ```
5. **Performance**: Use pagination for large datasets to avoid timeouts
6. **Debugging**: Add `-v` flag for verbose output:
   ```bash
   curl -v -X GET "http://localhost:8000/jobs/api/job-details/"
   ``` 