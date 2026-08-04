from django.urls import include, path
from rest_framework.routers import DefaultRouter

from jobs.api.views.career_link import CareerLinkViewSet
from jobs.api.views.job_detail import JobDetailViewSet
from jobs.api.views.job_listing_page import JobListingPageViewSet
from jobs.api.views.job_link import JobLinkViewSet

app_name = "jobs"

router = DefaultRouter()
router.register(r"api/career-links", CareerLinkViewSet, basename="career-link")
router.register(r"api/job-listing-pages", JobListingPageViewSet, basename="job-listing-page")
router.register(r"api/job-details", JobDetailViewSet, basename="job-detail")
router.register(r"api/job-links", JobLinkViewSet, basename="job-link")

urlpatterns = [
    path("", include(router.urls)),
]
