# Job Details API Documentation

This document describes the API endpoints for accessing job details from all firms.

## Base URL
```
http://localhost:8000/jobs/
```

## Authentication
Currently, all endpoints are publicly accessible (no authentication required).

## Important Note
**By default, the API only returns job details with "Success" status (completed jobs).**
To get all job details regardless of status, use `include_all_statuses=true`.

## Endpoints

### 1. List All Job Details
**GET** `/jobs/api/job-details/`

Returns a paginated list of job details from all firms. By default, only returns job details with successful status.

**Query Parameters:**
- `include_all_statuses` (boolean): Include all job details regardless of status (default: false)
- `page`: Page number (default: 1)
- `page_size`: Number of items per page (default: 20, max: 100)
- `firm_name`: Filter by firm name (case-insensitive)
- `practice_area`: Filter by practice area (case-insensitive)
- `seniority_level`: Filter by seniority level (case-insensitive)
- `city`: Filter by city (case-insensitive)
- `status`: Filter by status (case-insensitive, only works when include_all_statuses=true)
- `created_at_after`: Filter by creation date (YYYY-MM-DD)
- `created_at_before`: Filter by creation date (YYYY-MM-DD)

**Example Request (Completed Jobs Only):**
```
GET /jobs/api/job-details/?page=1&practice_area=corporate&city=New York
```

**Example Request (All Jobs):**
```
GET /jobs/api/job-details/?include_all_statuses=true&page=1&practice_area=corporate
```

**Example Response:**
```json
{
    "count": 150,
    "next": "http://localhost:8000/jobs/api/job-details/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "firm_name": "Smith & Associates",
            "firm_website": "https://smithlaw.com",
            "job_url": "https://smithlaw.com/careers/associate",
            "seniority_level": "Associate",
            "practice_area": "Corporate Law",
            "city": "New York",
            "status": "Success",
            "message": "Job details extracted successfully",
            "created_at": "2024-01-15T10:30:00Z"
        }
    ]
}
```

### 2. Get Single Job Detail
**GET** `/jobs/api/job-details/{id}/`

Returns detailed information about a specific job detail (works for any status).

**Example Request:**
```
GET /jobs/api/job-details/1/
```

**Example Response:**
```json
{
    "id": 1,
    "firm": {
        "id": 1,
        "name": "Smith & Associates",
        "website": "https://smithlaw.com"
    },
    "job_link": {
        "id": 1,
        "firm": {
            "id": 1,
            "name": "Smith & Associates",
            "website": "https://smithlaw.com"
        },
        "job_listing_page": {
            "id": 1,
            "firm": {
                "id": 1,
                "name": "Smith & Associates",
                "website": "https://smithlaw.com"
            },
            "career_link": {
                "id": 1,
                "firm": {
                    "id": 1,
                    "name": "Smith & Associates",
                    "website": "https://smithlaw.com"
                },
                "career_page_link": "https://smithlaw.com/careers",
                "status": "completed",
                "created_at": "2024-01-15T10:00:00Z",
                "updated_at": "2024-01-15T10:05:00Z"
            },
            "job_listing_page_link": "https://smithlaw.com/careers/jobs",
            "status": "visited",
            "processing_status": "completed",
            "created_at": "2024-01-15T10:10:00Z",
            "updated_at": "2024-01-15T10:15:00Z"
        },
        "job_url": "https://smithlaw.com/careers/associate",
        "job_container": "<div>Job description HTML...</div>",
        "status": "completed",
        "created_at": "2024-01-15T10:20:00Z",
        "updated_at": "2024-01-15T10:25:00Z"
    },
    "job_url": "https://smithlaw.com/careers/associate",
    "seniority_level": "Associate",
    "practice_area": "Corporate Law",
    "city": "New York",
    "detail": "Full job description HTML content...",
    "status": "Success",
    "message": "Job details extracted successfully",
    "openai_result": "Raw OpenAI analysis result...",
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
}
```

### 3. Get Job Details Grouped by Firm
**GET** `/jobs/api/job-details/by_firm/`

Returns job details grouped by firm. By default, only returns job details with successful status.

**Query Parameters:**
- `firm_id`: Filter by specific firm ID (optional)
- `include_all_statuses` (boolean): Include all job details regardless of status (default: false)

**Example Request (Completed Jobs Only):**
```
GET /jobs/api/job-details/by_firm/
```

**Example Request (All Jobs):**
```
GET /jobs/api/job-details/by_firm/?include_all_statuses=true
```

**Example Response:**
```json
{
    "firms": [
        {
            "firm_name": "Smith & Associates",
            "firm_website": "https://smithlaw.com",
            "job_count": 5,
            "jobs": [
                {
                    "id": 1,
                    "firm_name": "Smith & Associates",
                    "firm_website": "https://smithlaw.com",
                    "job_url": "https://smithlaw.com/careers/associate",
                    "seniority_level": "Associate",
                    "practice_area": "Corporate Law",
                    "city": "New York",
                    "status": "Success",
                    "message": "Job details extracted successfully",
                    "created_at": "2024-01-15T10:30:00Z"
                }
            ]
        }
    ],
    "total_firms": 1,
    "total_jobs": 5
}
```

### 4. Get Statistics
**GET** `/jobs/api/job-details/statistics/`

Returns statistics about job details. By default, only includes job details with successful status.

**Query Parameters:**
- `include_all_statuses` (boolean): Include all job details regardless of status (default: false)

**Example Request (Completed Jobs Only):**
```
GET /jobs/api/job-details/statistics/
```

**Example Request (All Jobs):**
```
GET /jobs/api/job-details/statistics/?include_all_statuses=true
```

**Example Response:**
```json
{
    "total_jobs": 150,
    "total_firms": 25,
    "practice_areas": {
        "Corporate Law": 45,
        "Litigation": 30,
        "Real Estate": 25,
        "Intellectual Property": 20,
        "Tax": 15,
        "Other": 15
    },
    "seniority_levels": {
        "Associate": 60,
        "Senior Associate": 40,
        "Partner": 25,
        "Junior Associate": 15,
        "Other": 10
    },
    "cities": {
        "New York": 50,
        "Los Angeles": 30,
        "Chicago": 25,
        "Washington DC": 20,
        "San Francisco": 15,
        "Other": 10
    },
    "statuses": {
        "Success": 140,
        "Warning": 8,
        "Error": 2
    }
}
```

## Error Responses

### 404 Not Found
```json
{
    "detail": "Not found."
}
```

### 400 Bad Request
```json
{
    "detail": "Invalid filter parameters."
}
```

### 500 Internal Server Error
```json
{
    "detail": "Internal server error."
}
```

## Pagination

All list endpoints support pagination with the following response format:

```json
{
    "count": 150,
    "next": "http://localhost:8000/jobs/api/job-details/?page=2",
    "previous": null,
    "results": [...]
}
```

## Filtering

### Default Behavior
By default, all endpoints only return job details with "Success" status. This ensures that your frontend only displays jobs that have been successfully processed and analyzed.

### Include All Statuses
To get job details with any status (including failed or error jobs), use the `include_all_statuses=true` parameter:

```
GET /jobs/api/job-details/?include_all_statuses=true
```

### Status Filtering
Status filtering only works when `include_all_statuses=true`:

```
GET /jobs/api/job-details/?include_all_statuses=true&status=Error
```

### Combined Filters
You can combine multiple filters:

```
GET /jobs/api/job-details/?practice_area=corporate&city=New York&seniority_level=associate
```

## CORS

The API supports CORS for cross-origin requests from your Next.js frontend.

## Rate Limiting

Currently, there are no rate limits implemented. Consider implementing rate limiting for production use.

## Next Steps for Frontend Integration

1. **Install dependencies** in your Next.js project:
   ```bash
   npm install axios
   ```

2. **Create API service** in your Next.js project:
   ```javascript
   // services/api.js
   import axios from 'axios';

   const API_BASE_URL = 'http://localhost:8000/jobs/api';

   export const jobDetailsApi = {
     // Get completed jobs only (default)
     getAll: (params = {}) => axios.get(`${API_BASE_URL}/job-details/`, { params }),
     
     // Get all jobs (including failed/error jobs)
     getAllIncludingFailed: (params = {}) => axios.get(`${API_BASE_URL}/job-details/`, { 
       params: { ...params, include_all_statuses: true } 
     }),
     
     getById: (id) => axios.get(`${API_BASE_URL}/job-details/${id}/`),
     
     // Get completed jobs grouped by firm
     getByFirm: (firmId = null) => {
       const params = firmId ? { firm_id: firmId } : {};
       return axios.get(`${API_BASE_URL}/job-details/by_firm/`, { params });
     },
     
     // Get all jobs grouped by firm
     getByFirmIncludingFailed: (firmId = null) => {
       const params = firmId ? { firm_id: firmId, include_all_statuses: true } : { include_all_statuses: true };
       return axios.get(`${API_BASE_URL}/job-details/by_firm/`, { params });
     },
     
     // Get statistics for completed jobs only
     getStatistics: () => axios.get(`${API_BASE_URL}/job-details/statistics/`),
     
     // Get statistics for all jobs
     getStatisticsIncludingFailed: () => axios.get(`${API_BASE_URL}/job-details/statistics/?include_all_statuses=true`),
   };
   ```

3. **Use in your Next.js components**:
   ```javascript
   import { useEffect, useState } from 'react';
   import { jobDetailsApi } from '../services/api';

   export default function JobDetailsPage() {
     const [jobDetails, setJobDetails] = useState([]);
     const [loading, setLoading] = useState(true);

     useEffect(() => {
       const fetchJobDetails = async () => {
         try {
           // This will only get completed jobs by default
           const response = await jobDetailsApi.getAll({ page: 1 });
           setJobDetails(response.data.results);
         } catch (error) {
           console.error('Error fetching job details:', error);
         } finally {
           setLoading(false);
         }
       };

       fetchJobDetails();
     }, []);

     if (loading) return <div>Loading...</div>;

     return (
       <div>
         {jobDetails.map(job => (
           <div key={job.id}>
             <h3>{job.firm_name}</h3>
             <p>{job.practice_area} - {job.seniority_level}</p>
             <p>{job.city}</p>
             <p>Status: {job.status}</p>
           </div>
         ))}
       </div>
     );
   }
   ```

4. **For debugging failed jobs**:
   ```javascript
   // Get all jobs including failed ones for debugging
   const response = await jobDetailsApi.getAllIncludingFailed({ page: 1 });
   const allJobs = response.data.results;
   
   // Filter to see only failed jobs
   const failedJobs = allJobs.filter(job => job.status === 'Error');
   console.log('Failed jobs:', failedJobs);
   ```
   