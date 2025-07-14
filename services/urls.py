from django.urls import path
from services.views import (
    # Weekly Services views
    get_weekly_services_status,
    trigger_weekly_services,
    force_weekly_services,
    # Cleanup views
    trigger_cleanup_old_jobs,
    get_cleanup_status,
    trigger_cleanup_force,
)

urlpatterns = [
    # Weekly Services Management URLs
    path("weekly/status/", get_weekly_services_status, name="get_weekly_services_status"),
    path("weekly/trigger/", trigger_weekly_services, name="trigger_weekly_services"),
    path("weekly/force/", force_weekly_services, name="force_weekly_services"),
    # Cleanup Management URLs
    path("cleanup/trigger/", trigger_cleanup_old_jobs, name="trigger_cleanup_old_jobs"),
    path("cleanup/status/", get_cleanup_status, name="get_cleanup_status"),
    path("cleanup/force/", trigger_cleanup_force, name="trigger_cleanup_force"),
]
