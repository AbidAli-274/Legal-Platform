from decimal import Decimal

from crm.models import Deal
from crm.services import pipeline_summary


def test_summary_lists_every_stage_in_order(db):
    summary = pipeline_summary()
    assert [s["stage"] for s in summary["stages"]] == [
        "lead",
        "qualified",
        "proposal",
        "negotiation",
        "won",
        "lost",
    ]
    assert summary["weighted_open_pipeline"] == Decimal("0")


def test_summary_totals_and_weighting(company):
    Deal.objects.create(title="A", company=company, amount=1000, stage="lead")
    Deal.objects.create(title="B", company=company, amount=2000, stage="proposal")
    Deal.objects.create(title="C", company=company, amount=5000, stage="won")
    summary = pipeline_summary()
    by_stage = {s["stage"]: s for s in summary["stages"]}
    assert by_stage["lead"]["count"] == 1
    assert by_stage["proposal"]["total"] == Decimal("2000")
    assert summary["weighted_open_pipeline"] == Decimal("1100")
    assert summary["won_total"] == Decimal("5000")
