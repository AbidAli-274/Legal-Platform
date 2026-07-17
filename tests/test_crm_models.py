from decimal import Decimal

import pytest

from crm.models import Activity, Contact, Deal, Tag


def test_contact_full_name_and_str(company):
    contact = Contact.objects.create(company=company, first_name="Ada", last_name="Lovelace")
    assert contact.full_name == "Ada Lovelace"
    assert str(contact) == "Ada Lovelace"


def test_contact_full_name_without_last_name(db):
    assert Contact.objects.create(first_name="Plato").full_name == "Plato"


def test_company_can_link_to_a_scraped_firm(firm):
    from crm.models import Company

    company = Company.objects.create(name="Acme CRM", firm=firm)
    assert firm.company == company


def test_tags_are_unique(db):
    from django.db import IntegrityError, transaction

    Tag.objects.create(name="vip")
    with pytest.raises(IntegrityError), transaction.atomic():
        Tag.objects.create(name="vip")


def test_deal_probability_and_weighted_amount(deal):
    assert deal.probability == 10
    assert deal.weighted_amount == Decimal("1000")
    deal.stage = Deal.Stage.NEGOTIATION
    assert deal.weighted_amount == Decimal("7500")


def test_deal_is_open_until_won_or_lost(deal):
    assert deal.is_open
    deal.stage = Deal.Stage.LOST
    assert not deal.is_open


def test_move_to_records_history_and_close_time(deal, admin_user):
    change = deal.move_to(Deal.Stage.WON, user=admin_user, note="Signed")
    deal.refresh_from_db()
    assert deal.stage == "won"
    assert deal.closed_at is not None
    assert (change.from_stage, change.to_stage, change.changed_by) == ("lead", "won", admin_user)
    assert deal.stage_changes.count() == 1


def test_move_to_same_stage_is_a_no_op(deal):
    assert deal.move_to(Deal.Stage.LEAD) is None
    assert deal.stage_changes.count() == 0


def test_reopening_a_deal_clears_the_close_time(deal):
    deal.move_to(Deal.Stage.LOST)
    deal.move_to(Deal.Stage.PROPOSAL)
    deal.refresh_from_db()
    assert deal.closed_at is None


def test_move_to_rejects_unknown_stage(deal):
    with pytest.raises(ValueError):
        deal.move_to("banana")


def test_activity_complete_is_idempotent(company):
    activity = Activity.objects.create(kind="task", subject="Call back", company=company)
    assert not activity.is_completed
    activity.complete()
    first = activity.completed_at
    activity.complete()
    assert activity.is_completed and activity.completed_at == first
