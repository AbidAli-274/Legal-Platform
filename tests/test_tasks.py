from datetime import timedelta
from unittest import mock

from django.utils import timezone

from jobs.models import JobDetail, JobLink, JobListingPage
from services import tasks
from services.models import ServiceRun


def make_detail(firm, age_days):
    detail = JobDetail.objects.create(firm=firm, job_title="Old")
    JobDetail.objects.filter(pk=detail.pk).update(created_at=timezone.now() - timedelta(days=age_days))
    return detail


def test_cleanup_deletes_only_old_details(firm):
    old = make_detail(firm, 90)
    fresh = make_detail(firm, 5)
    result = tasks.cleanup_old_jobs()
    assert result["status"] == "completed"
    assert not JobDetail.objects.filter(pk=old.pk).exists()
    assert JobDetail.objects.filter(pk=fresh.pk).exists()


def test_scrape_marks_pages_without_links_as_failed(firm):
    page = JobListingPage.objects.create(
        firm=firm, job_listing_page_link="https://acme.example/jobs", status="job-listed"
    )
    with mock.patch(
        "services.job_listing.job_scrapper.job_scrapper_module.scrape_job_listing_page_to_model"
    ):
        result = tasks.scrape_all_job_listing_pages()
    page.refresh_from_db()
    assert page.processing_status == "failed"
    assert result["error_count"] == 1


def test_scrape_marks_pages_with_links_as_completed(firm):
    page = JobListingPage.objects.create(
        firm=firm, job_listing_page_link="https://acme.example/jobs", status="job-listed"
    )

    def fake_scrape(listing_page):
        JobLink.objects.create(firm=firm, job_listing_page=listing_page, job_url="https://acme.example/1")

    with mock.patch(
        "services.job_listing.job_scrapper.job_scrapper_module.scrape_job_listing_page_to_model",
        side_effect=fake_scrape,
    ):
        result = tasks.scrape_all_job_listing_pages()
    page.refresh_from_db()
    assert page.processing_status == "completed"
    assert result["success_count"] == 1


def test_weekly_services_records_a_run(db):
    summary = {"status": "completed", "processed_count": 2, "success_count": 2, "error_count": 0}
    with mock.patch.object(tasks, "scrape_all_job_listing_pages", return_value=summary):
        result = tasks.run_weekly_services()
    run = ServiceRun.objects.get(pk=result["run_id"])
    assert run.status == "completed"
    assert run.job_links_extracted == 2


def test_weekly_services_skips_when_a_run_is_in_progress(db):
    ServiceRun.objects.create()
    with mock.patch.object(tasks, "scrape_all_job_listing_pages") as scrape:
        result = tasks.run_weekly_services()
    assert result == {"status": "skipped", "reason": "run_in_progress"}
    scrape.assert_not_called()


def test_cleanup_respects_retention_setting(firm, settings):
    settings.JOB_RETENTION_DAYS = 120
    detail = make_detail(firm, 90)
    tasks.cleanup_old_jobs()
    assert JobDetail.objects.filter(pk=detail.pk).exists()
