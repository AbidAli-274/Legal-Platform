from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import TimestampedModel


class Tag(TimestampedModel):
    """A free-form label that can be attached to companies and contacts."""

    name = models.CharField(max_length=50, unique=True)
    color = models.CharField(max_length=7, default="#6b7280", help_text="Hex colour, e.g. #3b82f6")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Company(TimestampedModel):
    """An organisation the team is talking to, optionally linked to a scraped firm."""

    class Size(models.TextChoices):
        SMALL = "small", "1-50"
        MEDIUM = "medium", "51-500"
        LARGE = "large", "501+"

    name = models.CharField(max_length=255)
    firm = models.OneToOneField(
        "firms.Firm",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="company",
    )
    website = models.URLField(blank=True, default="")
    industry = models.CharField(max_length=100, blank=True, default="")
    size = models.CharField(max_length=10, choices=Size.choices, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    tags = models.ManyToManyField(Tag, blank=True, related_name="companies")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="owned_companies",
    )

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "companies"

    def __str__(self):
        return self.name


class Contact(TimestampedModel):
    """A person at a company."""

    company = models.ForeignKey(
        Company, null=True, blank=True, on_delete=models.SET_NULL, related_name="contacts"
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=40, blank=True, default="")
    job_title = models.CharField(max_length=150, blank=True, default="")
    is_primary = models.BooleanField(default=False)
    tags = models.ManyToManyField(Tag, blank=True, related_name="contacts")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="owned_contacts",
    )

    class Meta:
        ordering = ["last_name", "first_name"]

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self):
        return self.full_name


class Deal(TimestampedModel):
    """A sales opportunity moving through the pipeline."""

    class Stage(models.TextChoices):
        LEAD = "lead", "Lead"
        QUALIFIED = "qualified", "Qualified"
        PROPOSAL = "proposal", "Proposal"
        NEGOTIATION = "negotiation", "Negotiation"
        WON = "won", "Won"
        LOST = "lost", "Lost"

    # Likelihood of closing at each stage, used for the weighted pipeline value.
    PROBABILITY = {
        Stage.LEAD: 10,
        Stage.QUALIFIED: 25,
        Stage.PROPOSAL: 50,
        Stage.NEGOTIATION: 75,
        Stage.WON: 100,
        Stage.LOST: 0,
    }
    CLOSED_STAGES = (Stage.WON, Stage.LOST)

    title = models.CharField(max_length=255)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="deals")
    contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.SET_NULL, related_name="deals"
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default="USD")
    stage = models.CharField(
        max_length=20, choices=Stage.choices, default=Stage.LEAD, db_index=True
    )
    expected_close_date = models.DateField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="owned_deals",
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["company", "stage"], name="deal_company_stage_idx")]

    def __str__(self):
        return self.title

    def move_to(self, stage, user=None, note=""):
        """Move the deal to ``stage``, recording history and the close time.

        Returns the new ``DealStageChange``, or ``None`` if the stage is unchanged.
        """
        if stage not in self.Stage.values:
            raise ValueError(f"Unknown stage: {stage}")
        if stage == self.stage:
            return None
        change = DealStageChange(
            deal=self, from_stage=self.stage, to_stage=stage, changed_by=user, note=note
        )
        self.stage = stage
        self.closed_at = timezone.now() if stage in self.CLOSED_STAGES else None
        self.save(update_fields=["stage", "closed_at", "updated_at"])
        change.save()
        return change

    @property
    def probability(self):
        return self.PROBABILITY[self.stage]

    @property
    def weighted_amount(self):
        return self.amount * self.probability / 100

    @property
    def is_open(self):
        return self.stage not in self.CLOSED_STAGES


class DealStageChange(models.Model):
    """One entry in a deal's stage history."""

    deal = models.ForeignKey(Deal, on_delete=models.CASCADE, related_name="stage_changes")
    from_stage = models.CharField(max_length=20, choices=Deal.Stage.choices)
    to_stage = models.CharField(max_length=20, choices=Deal.Stage.choices)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="deal_stage_changes",
    )
    note = models.CharField(max_length=255, blank=True, default="")
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at", "-id"]

    def __str__(self):
        return f"{self.deal_id}: {self.from_stage} -> {self.to_stage}"


class Activity(TimestampedModel):
    """A call, email, meeting, note or task tied to a company, contact or deal."""

    class Kind(models.TextChoices):
        CALL = "call", "Call"
        EMAIL = "email", "Email"
        MEETING = "meeting", "Meeting"
        NOTE = "note", "Note"
        TASK = "task", "Task"

    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.NOTE, db_index=True)
    subject = models.CharField(max_length=255)
    body = models.TextField(blank=True, default="")
    company = models.ForeignKey(
        Company, null=True, blank=True, on_delete=models.CASCADE, related_name="activities"
    )
    contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.CASCADE, related_name="activities"
    )
    deal = models.ForeignKey(
        Deal, null=True, blank=True, on_delete=models.CASCADE, related_name="activities"
    )
    due_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="activities",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "activities"

    def __str__(self):
        return f"{self.get_kind_display()}: {self.subject}"

    @property
    def is_completed(self):
        return self.completed_at is not None

    def complete(self):
        """Mark the activity done (idempotent)."""
        if self.completed_at is None:
            self.completed_at = timezone.now()
            self.save(update_fields=["completed_at", "updated_at"])
