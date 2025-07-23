# Jobs API Documentation

This document provides comprehensive information about the Jobs API endpoints, which follow a consistent pattern with comprehensive filtering, pagination, and Swagger documentation.

## Overview

The Jobs API provides RESTful endpoints for managing and querying job-related data including job details, career links, job listing pages, and job links. All endpoints are read-only and include comprehensive filtering, pagination, and Swagger documentation.

## Base URL

```
/jobs/
```

## Available Endpoints

### 1. Job Details API

#### List Job Details
- **URL**: `/jobs/api/job-details/`
- **Method**: `GET`
- **Description**: List all job details with optional filtering and pagination
- **Query Parameters**:
  - `page`: Page number (default: 1)
  - `page_size`: Items per page (default: 20, max: 20)
  - `include_all_statuses`: Include all job details regardless of status (default: false)
  - `firm_name`: Filter by firm name (case-insensitive)
  - `practice_area`: Filter by practice area (case-insensitive)
  - `seniority_level`: Filter by seniority level (case-insensitive)
  - `city`: Filter by city (case-insensitive)
  - `status`: Filter by status (case-insensitive)
  - `created_at_after`: Filter by creation date after (YYYY-MM-DD)
  - `created_at_before`: Filter by creation date before (YYYY-MM-DD)
  - `email`: User email for saved/unsaved filtering
  - `saved_filter`: Filter by saved status (saved, unsaved, all)

#### Retrieve Job Detail
- **URL**: `/jobs/api/job-details/{id}/`
- **Method**: `GET`
- **Description**: Get detailed information about a specific job detail

#### Job Details by Firm
- **URL**: `/jobs/api/job-details/by_firm/`
- **Method**: `GET`
- **Description**: Get job details grouped by firm

#### Job Details Statistics
- **URL**: `/jobs/api/job-details/statistics/`
- **Method**: `GET`
- **Description**: Get statistics about job details including counts by practice area, seniority level, city, and status

### 2. Career Links API

#### List Career Links
- **URL**: `/jobs/api/career-links/`
- **Method**: `GET`
- **Description**: List all career links with optional filtering and pagination
- **Query Parameters**:
  - `page`: Page number (default: 1)
  - `page_size`: Items per page (default: 20, max: 100)
  - `firm_name`: Filter by firm name (case-insensitive)
  - `firm_domain`: Filter by firm domain (case-insensitive)
  - `firm`: Filter by firm ID
  - `career_page_link`: Filter by career page link (case-insensitive)
  - `status`: Filter by status (pending, in_progress, completed, failed, skipped)
  - `created_at_after`: Filter by creation date after (YYYY-MM-DD)
  - `created_at_before`: Filter by creation date before (YYYY-MM-DD)

#### Retrieve Career Link
- **URL**: `/jobs/api/career-links/{id}/`
- **Method**: `GET`
- **Description**: Get detailed information about a specific career link

#### Career Links Statistics
- **URL**: `/jobs/api/career-links/statistics/`
- **Method**: `GET`
- **Description**: Get statistics about career links including counts by status and firm

### 3. Job Listing Pages API

#### List Job Listing Pages
- **URL**: `/jobs/api/job-listing-pages/`
- **Method**: `GET`
- **Description**: List all job listing pages with optional filtering and pagination
- **Query Parameters**:
  - `page`: Page number (default: 1)
  - `page_size`: Items per page (default: 20, max: 100)
  - `firm_name`: Filter by firm name (case-insensitive)
  - `firm_domain`: Filter by firm domain (case-insensitive)
  - `firm`: Filter by firm ID
  - `career_link`: Filter by career link ID
  - `job_listing_page_link`: Filter by job listing page link (case-insensitive)
  - `status`: Filter by status (job-listed, visited, error)
  - `processing_status`: Filter by processing status (pending, in_progress, completed, failed, skipped)
  - `created_at_after`: Filter by creation date after (YYYY-MM-DD)
  - `created_at_before`: Filter by creation date before (YYYY-MM-DD)

#### Retrieve Job Listing Page
- **URL**: `/jobs/api/job-listing-pages/{id}/`
- **Method**: `GET`
- **Description**: Get detailed information about a specific job listing page

#### Job Listing Pages Statistics
- **URL**: `/jobs/api/job-listing-pages/statistics/`
- **Method**: `GET`
- **Description**: Get statistics about job listing pages including counts by status and firm

### 4. Job Links API

#### List Job Links
- **URL**: `/jobs/api/job-links/`
- **Method**: `GET`
- **Description**: List all job links with optional filtering and pagination
- **Query Parameters**:
  - `page`: Page number (default: 1)
  - `page_size`: Items per page (default: 20, max: 100)
  - `firm_name`: Filter by firm name (case-insensitive)
  - `firm_domain`: Filter by firm domain (case-insensitive)
  - `firm`: Filter by firm ID
  - `job_listing_page`: Filter by job listing page ID
  - `job_url`: Filter by job URL (case-insensitive)
  - `job_container_hash`: Filter by job container hash (case-insensitive)
  - `status`: Filter by status (pending, in_progress, completed, failed, skipped)
  - `created_at_after`: Filter by creation date after (YYYY-MM-DD)
  - `created_at_before`: Filter by creation date before (YYYY-MM-DD)

#### Retrieve Job Link
- **URL**: `/jobs/api/job-links/{id}/`
- **Method**: `GET`
- **Description**: Get detailed information about a specific job link

#### Job Links Statistics
- **URL**: `/jobs/api/job-links/statistics/`
- **Method**: `GET`
- **Description**: Get statistics about job links including counts by status and firm

### 5. Job Highlighting Endpoints

#### Highlight Job
- **URL**: `/jobs/api/job-links/{job_link_id}/highlight/`
- **Method**: `GET`
- **Description**: Render highlighted job content

#### Download Highlighted Job
- **URL**: `/jobs/api/job-links/{job_link_id}/download/`
- **Method**: `GET`
- **Description**: Download highlighted job content

#### Highlight Job Listing
- **URL**: `/jobs/api/job-listing-pages/{job_listing_page_id}/highlight/`
- **Method**: `GET`
- **Description**: Render highlighted job listing content

#### Download Highlighted Job Listing
- **URL**: `/jobs/api/job-listing-pages/{job_listing_page_id}/download/`
- **Method**: `GET`
- **Description**: Download highlighted job listing content

## Response Format

All endpoints return JSON responses with the following structure:

### List Responses
```json
{
  "count": 100,
  "next": "http://example.com/api/endpoint/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "firm_name": "Example Firm",
      "firm_domain": "example.com",
      "status": "completed",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### Detail Responses
```json
{
  "id": 1,
  "firm": {
    "id": 1,
    "name": "Example Firm",
    "domain": "example.com"
  },
  "firm_name": "Example Firm",
  "firm_domain": "example.com",
  "status": "completed",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### Statistics Responses
```json
{
  "total_items": 50,
  "firms_with_items": 25,
  "status_counts": {
    "completed": 30,
    "pending": 10,
    "processing": 5,
    "failed": 5
  },
  "items_by_firm": {
    "Example Firm": 10,
    "Another Firm": 5
  }
}
```

## Swagger Documentation

The API includes comprehensive Swagger documentation available at:
- Swagger UI: `/swagger/`
- ReDoc: `/redoc/`
- JSON Schema: `/swagger.json`
- YAML Schema: `/swagger.yaml`

All endpoints are properly tagged in Swagger:
- **Job Detail**: Job details endpoints
- **Career Link**: Career links endpoints
- **Job Listing Page**: Job listing pages endpoints
- **Job Link**: Job links endpoints

## Authentication

Currently, all endpoints are read-only and do not require authentication. Future versions may include authentication for write operations.

## Error Handling

The API follows standard HTTP status codes:
- `200`: Success
- `400`: Bad Request
- `404`: Not Found
- `500`: Internal Server Error

## Examples

### Get all job details with pagination
```bash
curl "http://localhost:8000/jobs/api/job-details/?page=1&page_size=10"
```

### Filter job details by practice area
```bash
curl "http://localhost:8000/jobs/api/job-details/?practice_area=litigation"
```

### Get career links for a specific firm
```bash
curl "http://localhost:8000/jobs/api/career-links/?firm=1"
```

### Get job listing pages with processing status
```bash
curl "http://localhost:8000/jobs/api/job-listing-pages/?processing_status=completed"
```

### Get job links with container content
```bash
curl "http://localhost:8000/jobs/api/job-links/?status=completed"
```

### Get statistics for all endpoints
```bash
curl "http://localhost:8000/jobs/api/job-details/statistics/"
curl "http://localhost:8000/jobs/api/career-links/statistics/"
curl "http://localhost:8000/jobs/api/job-listing-pages/statistics/"
curl "http://localhost:8000/jobs/api/job-links/statistics/"
```

## Architecture

The API follows a consistent architecture:

1. **Models**: Defined in `jobs/models/`
2. **Serializers**: Located in `jobs/api/serializers/`
3. **Views**: Located in `jobs/api/views/`
4. **Filters**: Located in `jobs/api/filters/`
5. **URLs**: Configured in `jobs/urls.py`

### Key Features

- **Pagination**: All list endpoints support pagination with configurable page sizes
- **Filtering**: Comprehensive filtering options for all fields
- **Swagger Integration**: Full OpenAPI documentation with proper tags
- **Statistics Endpoints**: Dedicated endpoints for aggregated data
- **Related Data**: Includes counts and progress information for related models
- **Logging**: Comprehensive logging for debugging and monitoring
- **Consistent Patterns**: All endpoints follow the same structure and conventions

## Dependencies

- Django REST Framework
- Django Filter
- drf-yasg (Swagger documentation)
- Django (core framework)

## Future Enhancements

- Write operations (POST, PUT, DELETE) with authentication
- Bulk operations
- Advanced search functionality
- Real-time updates via WebSockets
- Export functionality (CSV, Excel)
- Advanced analytics and reporting
- Job application tracking
- Email notifications
- Advanced filtering and sorting options 