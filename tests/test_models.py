from firms.models import CookieBannerRecord, Firm, Source
from jobs.models import JobLink, JobListingPage, ProcessingStatus
from services.models import ServiceRun


def test_firm_str_and_default_status(firm):
    assert str(firm) == "Acme LLP"
    assert firm.status == Firm.Status.PENDING


def test_firm_progress_counts_links(firm):
    JobLink.objects.create(firm=firm, job_url="https://acme.example/1", status="completed")
    JobLink.objects.create(firm=firm, job_url="https://acme.example/2", status="failed")
    JobLink.objects.create(firm=firm, job_url="https://acme.example/3", status="pending")
    assert firm.get_job_listing_progress() == (3, 2, 1)


def test_firm_progress_is_zero_without_links(firm):
    assert firm.get_job_listing_progress() == (0, 0, 0)


def test_source_and_cookie_record_belong_to_firm(firm):
    Source.objects.create(firm=firm, url="https://acme.example/careers")
    record = CookieBannerRecord.objects.create(firm=firm, instruction_type="css")
    assert firm.sources.count() == 1
    assert record.manual_check_status == CookieBannerRecord.ManualCheckStatus.PENDING


def test_update_processing_status_clears_error(firm):
    page = JobListingPage.objects.create(
        firm=firm,
        job_listing_page_link="https://acme.example/jobs",
        error_message="boom",
    )
    page.update_processing_status(ProcessingStatus.COMPLETED)
    page.refresh_from_db()
    assert page.processing_status == "completed"
    assert page.error_message is None


def test_service_run_mark_completed(db):
    run = ServiceRun.objects.create()
    assert run.completed_at is None
    run.mark_completed(ServiceRun.Status.FAILED)
    run.refresh_from_db()
    assert run.status == "failed"
    assert run.completed_at is not None


def test_firm_domain_is_normalised_on_save(db):
    firm = Firm.objects.create(name="Beta", domain="HTTPS://www.Beta.example/careers")
    assert firm.domain == "beta.example"
    assert firm.website_url == "https://beta.example"


def test_job_link_hash_is_filled_from_container(firm):
    link = JobLink.objects.create(
        firm=firm, job_url="https://acme.example/4", job_container="<li>  Associate  </li>"
    )
    same = JobLink.objects.create(
        firm=firm, job_url="https://acme.example/5", job_container="<li> Associate </li>"
    )
    assert link.job_container_hash == same.job_container_hash != ""


def test_job_url_is_unique_per_firm(firm):
    import pytest
    from django.db import IntegrityError, transaction

    JobLink.objects.create(firm=firm, job_url="https://acme.example/dup")
    with pytest.raises(IntegrityError), transaction.atomic():
        JobLink.objects.create(firm=firm, job_url="https://acme.example/dup")
    other = Firm.objects.create(name="Other", domain="other.example")
    JobLink.objects.create(firm=other, job_url="https://acme.example/dup")


def test_service_run_duration(db):
    run = ServiceRun.objects.create()
    assert run.duration is None
    run.mark_completed()
    assert run.duration is not None and run.duration.total_seconds() >= 0


def test_career_link_is_unique_per_firm(firm):
    import pytest
    from django.db import IntegrityError, transaction

    from jobs.models import CareerLink

    CareerLink.objects.create(firm=firm, career_page_link="https://acme.example/careers")
    with pytest.raises(IntegrityError), transaction.atomic():
        CareerLink.objects.create(firm=firm, career_page_link="https://acme.example/careers")
