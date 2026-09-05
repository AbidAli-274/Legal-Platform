"""Root URL configuration for the legalData project."""
from django.contrib import admin
from django.urls import include, path, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

from services.health import health

schema_view = get_schema_view(
    openapi.Info(
        title="Legal Data API",
        default_version="v1",
        description="API for firms, job listings, job details and attorney data.",
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("auth/", include("accounts.urls")),
    path("firms/", include("firms.urls")),
    path("jobs/", include("jobs.urls")),
    path("crm/", include("crm.urls")),
    path("", include("services.urls")),
    re_path(r"^swagger(?P<format>\.json|\.yaml)$", schema_view.without_ui(cache_timeout=0), name="schema-json"),
    re_path(r"^swagger/$", schema_view.with_ui("swagger", cache_timeout=0), name="schema-swagger-ui"),
    re_path(r"^redoc/$", schema_view.with_ui("redoc", cache_timeout=0), name="schema-redoc"),
]
