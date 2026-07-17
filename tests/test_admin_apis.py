import pytest

ENDPOINTS = [
    "/firms/api/firms/",
    "/firms/api/sources/",
    "/firms/api/cookie-banner-records/",
    "/jobs/api/career-links/",
    "/jobs/api/job-listing-pages/",
    "/jobs/api/job-links/",
    "/crm/api/companies/",
    "/crm/api/deals/",
]


@pytest.mark.parametrize("url", ENDPOINTS)
def test_admin_endpoints_reject_anonymous(api_client, url):
    assert api_client.get(url).status_code in (401, 403)


@pytest.mark.parametrize("url", ENDPOINTS)
def test_admin_endpoints_allow_staff(admin_client, url):
    assert admin_client.get(url).status_code == 200
