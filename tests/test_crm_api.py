import pytest

from crm.models import Activity, Contact, Deal


def results(response):
    return response.json()["results"]


def test_crm_endpoints_require_staff(api_client, company):
    for path in ("companies", "contacts", "deals", "activities", "tags"):
        assert api_client.get(f"/crm/api/{path}/").status_code in (401, 403)


def test_company_crud_and_search(admin_client):
    created = admin_client.post(
        "/crm/api/companies/", {"name": "Initech", "industry": "Software"}, format="json"
    )
    assert created.status_code == 201
    found = admin_client.get("/crm/api/companies/", {"search": "init"})
    assert [row["name"] for row in results(found)] == ["Initech"]


def test_company_contacts_and_deals_actions(admin_client, company, deal):
    Contact.objects.create(company=company, first_name="Ada")
    assert len(admin_client.get(f"/crm/api/companies/{company.id}/contacts/").json()) == 1
    assert len(admin_client.get(f"/crm/api/companies/{company.id}/deals/").json()) == 1


def test_contact_filter_by_company_name(admin_client, company):
    Contact.objects.create(company=company, first_name="Ada", email="ada@globex.example")
    Contact.objects.create(first_name="Loner")
    response = admin_client.get("/crm/api/contacts/", {"company_name": "glob"})
    assert [row["full_name"] for row in results(response)] == ["Ada"]


def test_deal_stage_cannot_be_set_directly(admin_client, company):
    response = admin_client.post(
        "/crm/api/deals/",
        {"title": "Big one", "company": company.id, "amount": "500.00", "stage": "won"},
        format="json",
    )
    assert response.status_code == 201
    assert response.json()["stage"] == "lead"


def test_deal_move_endpoint_records_history(admin_client, deal):
    response = admin_client.post(
        f"/crm/api/deals/{deal.id}/move/", {"stage": "qualified", "note": "Call went well"}, format="json"
    )
    assert response.status_code == 200
    body = response.json()
    assert body["stage"] == "qualified"
    assert body["stage_changes"][0]["note"] == "Call went well"


def test_deal_move_rejects_bad_stage(admin_client, deal):
    response = admin_client.post(f"/crm/api/deals/{deal.id}/move/", {"stage": "nope"}, format="json")
    assert response.status_code == 400


def test_deal_filters(admin_client, company):
    Deal.objects.create(title="Small", company=company, amount=100)
    won = Deal.objects.create(title="Big", company=company, amount=9000)
    won.move_to("won")
    assert [r["title"] for r in results(admin_client.get("/crm/api/deals/", {"min_amount": 1000}))] == ["Big"]
    assert [r["title"] for r in results(admin_client.get("/crm/api/deals/", {"is_open": "true"}))] == ["Small"]


def test_pipeline_endpoint(admin_client, deal):
    response = admin_client.get("/crm/api/deals/pipeline/")
    assert response.status_code == 200
    assert response.json()["stages"][0]["count"] == 1


def test_activity_needs_a_linked_record(admin_client):
    response = admin_client.post(
        "/crm/api/activities/", {"kind": "note", "subject": "Floating"}, format="json"
    )
    assert response.status_code == 400


def test_activity_complete_and_filters(admin_client, company):
    open_one = Activity.objects.create(kind="task", subject="Open", company=company)
    done = Activity.objects.create(kind="task", subject="Done", company=company)
    response = admin_client.post(f"/crm/api/activities/{done.id}/complete/")
    assert response.status_code == 200 and response.json()["is_completed"] is True
    pending = admin_client.get("/crm/api/activities/", {"completed": "false"})
    assert [r["subject"] for r in results(pending)] == ["Open"]
    assert open_one.pk
