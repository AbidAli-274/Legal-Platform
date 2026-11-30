from decimal import Decimal

from django.db.models import Count, Sum

from .models import Deal


def pipeline_summary():
    """Count and total value of deals per stage, plus the weighted open pipeline.

    Every stage is present in the result, in pipeline order, even when empty.
    """
    rows = {
        row["stage"]: row
        for row in Deal.objects.values("stage").annotate(count=Count("id"), total=Sum("amount"))
    }
    stages = []
    weighted_open = Decimal("0")
    for stage, label in Deal.Stage.choices:
        row = rows.get(stage, {})
        total = row.get("total") or Decimal("0")
        stages.append({"stage": stage, "label": label, "count": row.get("count", 0), "total": total})
        if stage not in Deal.CLOSED_STAGES:
            weighted_open += total * Deal.PROBABILITY[stage] / 100
    won = next(s["total"] for s in stages if s["stage"] == Deal.Stage.WON)
    return {"stages": stages, "weighted_open_pipeline": weighted_open, "won_total": won}
