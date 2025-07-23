from django.urls import path, include
from rest_framework.routers import DefaultRouter
from firms.api.views.firm import FirmViewSet
from firms.api.views.source import SourceViewSet
from firms.api.views.cookie_banner_record import CookieBannerRecordViewSet

app_name = "firms"

# Create a router for the API viewsets
router = DefaultRouter()
router.register(r"api/firms", FirmViewSet, basename="firm")
router.register(r"api/sources", SourceViewSet, basename="source")
router.register(r"api/cookie-banner-records", CookieBannerRecordViewSet, basename="cookie-banner-record")

urlpatterns = [
    # API URLs
    path("", include(router.urls)),
] 