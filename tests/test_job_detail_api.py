import pytest

from jobs.models import JobDetail

URL = "/jobs/api/job-details/"


@pytest.fixture
def details(firm):
    JobDetail.objects.create(firm=firm, job_title="Associate", status="Success", city="London")
    JobDetail.objects.create(firm=firm, job_title="Partner", status="Error", city="Paris")


def titles(response):
    return {row["job_title"] for row in response.json()["results"]}


def test_list_is_public_and_hides_failed_jobs(api_client, details):
    response = api_client.get(URL)
    assert response.status_code == 200
    assert titles(response) == {"Associate"}


def test_include_all_statuses(api_client, details):
    response = api_client.get(URL, {"include_all_statuses": "true"})
    assert titles(response) == {"Associate", "Partner"}


def test_filter_by_city(api_client, details):
    response = api_client.get(URL, {"city": "lon"})
    assert titles(response) == {"Associate"}


def test_statistics(api_client, details):
    response = api_client.get(URL + "statistics/", {"include_all_statuses": "true"})
    assert response.status_code == 200
    assert response.json()["total"] == 2


def test_create_requires_admin(api_client, admin_client, firm):
    payload = {"firm": firm.id, "job_title": "Counsel", "status": "Success"}
    assert api_client.post(URL, payload, format="json").status_code in (401, 403)
    assert admin_client.post(URL, payload, format="json").status_code == 201


def test_create_rejects_unknown_status(admin_client, firm):
    payload = {"firm": firm.id, "job_title": "Counsel", "status": "Banana"}
    response = admin_client.post(URL, payload, format="json")
    assert response.status_code == 400
    assert "status" in response.json()


def test_search_matches_title(api_client, details):
    response = api_client.get(URL, {"search": "assoc"})
    assert titles(response) == {"Associate"}


def test_ordering_by_title(api_client, details):
    response = api_client.get(URL, {"include_all_statuses": "true", "ordering": "job_title"})
    assert [row["job_title"] for row in response.json()["results"]] == ["Associate", "Partner"]
