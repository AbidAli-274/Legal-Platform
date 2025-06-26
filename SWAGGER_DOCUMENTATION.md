# Swagger API Documentation Guide

## Overview

Your Django REST Framework API now includes comprehensive Swagger/OpenAPI documentation that provides an interactive interface for testing and exploring your endpoints.

## Accessing Swagger Documentation

### 1. Swagger UI (Interactive)
**URL:** `http://localhost:8000/swagger/`

This provides an interactive web interface where you can:
- Browse all available endpoints
- See request/response schemas
- Test API calls directly from the browser
- View parameter descriptions and types
- See example requests and responses

### 2. ReDoc (Alternative Documentation)
**URL:** `http://localhost:8000/redoc/`

This provides a more readable, documentation-focused view of your API.

### 3. OpenAPI Schema (JSON)
**URL:** `http://localhost:8000/swagger.json`

This returns the raw OpenAPI specification in JSON format, useful for:
- Code generation
- Integration with other tools
- Importing into other API documentation platforms

### 4. OpenAPI Schema (YAML)
**URL:** `http://localhost:8000/swagger.yaml`

This returns the raw OpenAPI specification in YAML format.

## Features Included

### 🔍 **Interactive Testing**
- Test all endpoints directly from the browser
- No need for curl or Postman for basic testing
- Real-time parameter validation
- See actual responses

### 📚 **Comprehensive Documentation**
- Detailed parameter descriptions
- Request/response schemas
- Example values
- Error responses
- Data types and formats

### 🎯 **Filtering and Pagination**
- All query parameters documented
- Pagination controls
- Filter options clearly explained
- Date range filtering

### 📊 **Statistics and Analytics**
- Statistics endpoint documentation
- Grouped data endpoints
- Response structure explanations

## Available Endpoints in Swagger

### 1. **List Job Details**
- **Path:** `GET /jobs/api/job-details/`
- **Description:** List all job details with filtering and pagination
- **Parameters:**
  - `page` (integer): Page number for pagination
  - `page_size` (integer): Number of items per page (max 100)
  - `firm_name` (string): Filter by firm name
  - `practice_area` (string): Filter by practice area
  - `seniority_level` (string): Filter by seniority level
  - `city` (string): Filter by city
  - `status` (string): Filter by status
  - `created_at_after` (date): Filter by creation date after
  - `created_at_before` (date): Filter by creation date before

### 2. **Retrieve Job Detail**
- **Path:** `GET /jobs/api/job-details/{id}/`
- **Description:** Get detailed information about a specific job
- **Parameters:**
  - `id` (integer): Job detail ID

### 3. **Get Jobs by Firm**
- **Path:** `GET /jobs/api/job-details/by_firm/`
- **Description:** Get job details grouped by firm
- **Parameters:**
  - `firm_id` (integer, optional): Filter by specific firm ID

### 4. **Get Statistics**
- **Path:** `GET /jobs/api/job-details/statistics/`
- **Description:** Get statistics about job details

## How to Use Swagger UI

### Step 1: Access Swagger UI
1. Start your Django server: `python manage.py runserver`
2. Open your browser and go to: `http://localhost:8000/swagger/`

### Step 2: Explore Endpoints
1. You'll see all available endpoints listed
2. Click on any endpoint to expand it
3. Read the description and parameters

### Step 3: Test an Endpoint
1. Click the "Try it out" button for any endpoint
2. Fill in the parameters (if any)
3. Click "Execute"
4. View the response

### Step 4: View Response Schema
1. Expand the response section
2. See the expected response format
3. View example responses

## Example Usage in Swagger UI

### Testing List Job Details
1. Go to `GET /jobs/api/job-details/`
2. Click "Try it out"
3. Set parameters:
   - `page`: 1
   - `page_size`: 10
   - `practice_area`: corporate
4. Click "Execute"
5. View the response

### Testing Filtering
1. Go to `GET /jobs/api/job-details/`
2. Click "Try it out"
3. Set filters:
   - `city`: New York
   - `seniority_level`: associate
4. Click "Execute"
5. See filtered results

## Benefits for Development

### 🚀 **Faster Development**
- No need to remember endpoint URLs
- Automatic parameter validation
- Real-time testing without external tools

### 🔧 **Better Debugging**
- See exact request/response format
- Test edge cases easily
- Validate data structures

### 📖 **Documentation**
- Self-documenting API
- Always up-to-date with code
- Easy to share with team members

### 🎯 **Client Integration**
- Frontend developers can explore API easily
- Clear understanding of data structures
- Example requests for implementation

## Customization Options

### Update API Information
Edit the schema view in `legalData/urls.py`:

```python
schema_view = get_schema_view(
    openapi.Info(
        title="Your Custom API Title",
        default_version='v1',
        description="Your custom description",
        terms_of_service="https://your-terms.com",
        contact=openapi.Contact(email="your-email@domain.com"),
        license=openapi.License(name="Your License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)
```

### Add More Documentation
Use `@swagger_auto_schema` decorator on your views:

```python
@swagger_auto_schema(
    operation_description="Your custom description",
    manual_parameters=[
        openapi.Parameter(
            'param_name',
            openapi.IN_QUERY,
            description="Parameter description",
            type=openapi.TYPE_STRING
        )
    ],
    responses={
        200: YourSerializer,
        400: openapi.Response(description="Bad request")
    }
)
def your_view(self, request):
    # Your view logic
    pass
```

## Security Considerations

### Current Setup
- Swagger UI is publicly accessible
- No authentication required
- Suitable for development

### Production Recommendations
1. **Add Authentication:**
   ```python
   permission_classes=(permissions.IsAuthenticated,)
   ```

2. **Restrict Access:**
   ```python
   # Only show in development
   if settings.DEBUG:
       urlpatterns += [
           re_path(r'^swagger/$', schema_view.with_ui('swagger', cache_timeout=0)),
       ]
   ```

3. **Add API Keys:**
   ```python
   # In your views
   @swagger_auto_schema(
       manual_parameters=[
           openapi.Parameter(
               'api_key',
               openapi.IN_HEADER,
               description="API Key",
               type=openapi.TYPE_STRING,
               required=True
           )
       ]
   )
   ```

## Troubleshooting

### Common Issues

1. **Swagger not loading:**
   - Check if `drf-yasg` is installed
   - Verify it's in `INSTALLED_APPS`
   - Check Django server logs

2. **Endpoints not showing:**
   - Ensure views have proper decorators
   - Check URL routing
   - Verify serializer imports

3. **Schema errors:**
   - Check for circular imports
   - Verify serializer definitions
   - Check for missing fields

### Debug Commands
```bash
# Check if drf-yasg is installed
pip list | grep drf-yasg

# Check Django settings
python manage.py check

# Test schema generation
python manage.py shell
>>> from drf_yasg.generators import OpenAPISchemaGenerator
>>> generator = OpenAPISchemaGenerator()
>>> schema = generator.get_schema(request=None, public=True)
```

## Next Steps

1. **Install the new dependency:**
   ```bash
   pip install drf-yasg==1.21.7
   ```

2. **Start your server:**
   ```bash
   python manage.py runserver
   ```

3. **Access Swagger UI:**
   - Go to: `http://localhost:8000/swagger/`
   - Explore your API documentation
   - Test your endpoints

4. **Share with your team:**
   - Share the Swagger URL
   - Use for frontend development
   - Document API changes

Your API now has professional-grade documentation that will make development much easier and more efficient! 