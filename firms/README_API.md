# Firms API Documentation

This document provides comprehensive information about the Firms API endpoints, which follow the same pattern as the existing Jobs API.

## Overview

The Firms API provides RESTful endpoints for managing and querying firm data, sources, and cookie banner records. All endpoints are read-only and include comprehensive filtering, pagination, and Swagger documentation.

## Base URL

```
/firms/
```

## Available Endpoints

### 1. Firms API

#### List Firms
- **URL**: `/firms/api/firms/`
- **Method**: `GET`
- **Description**: List all firms with optional filtering and pagination
- **Query Parameters**:
  - `page`: Page number (default: 1)
  - `page_size`: Items per page (default: 20, max: 100)
  - `name`: Filter by firm name (case-insensitive)
  - `domain`: Filter by firm domain (case-insensitive)
  - `status`: Filter by status (pending, processing, completed, failed)
  - `created_at_after`: Filter by creation date after (YYYY-MM-DD)
  - `created_at_before`: Filter by creation date before (YYYY-MM-DD)

#### Retrieve Firm
- **URL**: `/firms/api/firms/{id}/`
- **Method**: `GET`
- **Description**: Get detailed information about a specific firm

#### Firm Statistics
- **URL**: `/firms/api/firms/statistics/`
- **Method**: `GET`
- **Description**: Get statistics about firms including counts by status and processing progress

### 2. Sources API

#### List Sources
- **URL**: `/firms/api/sources/`
- **Method**: `GET`
- **Description**: List all sources with optional filtering and pagination
- **Query Parameters**:
  - `page`: Page number (default: 1)
  - `page_size`: Items per page (default: 20, max: 100)
  - `url`: Filter by URL (case-insensitive)
  - `firm_name`: Filter by firm name (case-insensitive)
  - `firm_domain`: Filter by firm domain (case-insensitive)
  - `firm`: Filter by firm ID
  - `created_at_after`: Filter by creation date after (YYYY-MM-DD)
  - `created_at_before`: Filter by creation date before (YYYY-MM-DD)

#### Retrieve Source
- **URL**: `/firms/api/sources/{id}/`
- **Method**: `GET`
- **Description**: Get detailed information about a specific source including HTML content

#### Source Statistics
- **URL**: `/firms/api/sources/statistics/`
- **Method**: `GET`
- **Description**: Get statistics about sources including counts by firm and content status

### 3. Cookie Banner Records API

#### List Cookie Banner Records
- **URL**: `/firms/api/cookie-banner-records/`
- **Method**: `GET`
- **Description**: List all cookie banner records with optional filtering and pagination
- **Query Parameters**:
  - `page`: Page number (default: 1)
  - `page_size`: Items per page (default: 20, max: 100)
  - `firm_name`: Filter by firm name (case-insensitive)
  - `firm_domain`: Filter by firm domain (case-insensitive)
  - `firm`: Filter by firm ID
  - `instruction_type`: Filter by instruction type (case-insensitive)
  - `status`: Filter by status (success, failed)
  - `manual_check_status`: Filter by manual check status (pending, flagged, cleared)
  - `created_by`: Filter by created by (case-insensitive)
  - `created_at_after`: Filter by creation date after (YYYY-MM-DD)
  - `created_at_before`: Filter by creation date before (YYYY-MM-DD)

#### Retrieve Cookie Banner Record
- **URL**: `/firms/api/cookie-banner-records/{id}/`
- **Method**: `GET`
- **Description**: Get detailed information about a specific cookie banner record

#### Cookie Banner Record Statistics
- **URL**: `/firms/api/cookie-banner-records/statistics/`
- **Method**: `GET`
- **Description**: Get statistics about cookie banner records including counts by status, firm, and manual check status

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
      "name": "Example Firm",
      "domain": "example.com",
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
  "name": "Example Firm",
  "domain": "example.com",
  "status": "completed",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "job_listing_progress": {
    "total_links": 5,
    "processed_links": 3,
    "completed_links": 2,
    "progress_percentage": 60.0
  },
  "sources_count": 10,
  "cookie_banner_records_count": 2
}
```

### Statistics Responses
```json
{
  "total_firms": 50,
  "status_counts": {
    "completed": 30,
    "pending": 10,
    "processing": 5,
    "failed": 5
  },
  "processing_progress": {
    "firms_with_career_links": 25,
    "firms_with_sources": 40,
    "firms_with_cookie_records": 15
  }
}
```

## Swagger Documentation

The API includes comprehensive Swagger documentation available at:
- Swagger UI: `/swagger/`
- ReDoc: `/redoc/`
- JSON Schema: `/swagger.json`
- YAML Schema: `/swagger.yaml`

## Authentication

Currently, all endpoints are read-only and do not require authentication. Future versions may include authentication for write operations.

## Error Handling

The API follows standard HTTP status codes:
- `200`: Success
- `400`: Bad Request
- `404`: Not Found
- `500`: Internal Server Error

## Examples

### Get all firms with pagination
```bash
curl "http://localhost:8000/firms/api/firms/?page=1&page_size=10"
```

### Filter firms by status
```bash
curl "http://localhost:8000/firms/api/firms/?status=completed"
```

### Get firm statistics
```bash
curl "http://localhost:8000/firms/api/firms/statistics/"
```

### Get sources for a specific firm
```bash
curl "http://localhost:8000/firms/api/sources/?firm=1"
```

### Get cookie banner records with manual check status
```bash
curl "http://localhost:8000/firms/api/cookie-banner-records/?manual_check_status=pending"
```

## Architecture

The API follows the same architecture as the Jobs API:

1. **Models**: Defined in `firms/models.py`
2. **Serializers**: Located in `firms/api/serializers/`
3. **Views**: Located in `firms/api/views/`
4. **Filters**: Located in `firms/api/filters/`
5. **URLs**: Configured in `firms/urls.py`

### Key Features

- **Pagination**: All list endpoints support pagination with configurable page sizes
- **Filtering**: Comprehensive filtering options for all fields
- **Swagger Integration**: Full OpenAPI documentation
- **Statistics Endpoints**: Dedicated endpoints for aggregated data
- **Related Data**: Includes counts and progress information for related models
- **Logging**: Comprehensive logging for debugging and monitoring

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