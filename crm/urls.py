from django.urls import include, path
from rest_framework.routers import DefaultRouter

from crm.api.views import (
    ActivityViewSet,
    CompanyViewSet,
    ContactViewSet,
    DealViewSet,
    TagViewSet,
)

app_name = "crm"

router = DefaultRouter()
router.register(r"api/tags", TagViewSet, basename="tag")
router.register(r"api/companies", CompanyViewSet, basename="company")
router.register(r"api/contacts", ContactViewSet, basename="contact")
router.register(r"api/deals", DealViewSet, basename="deal")
router.register(r"api/activities", ActivityViewSet, basename="activity")

urlpatterns = [path("", include(router.urls))]
