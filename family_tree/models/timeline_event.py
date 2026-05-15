import uuid

from django.core.exceptions import ValidationError
from django.db import models

from family_tree.models.family import Family
from family_tree.models.person import Person


class EventType(models.TextChoices):
    BIRTH = "birth", "Birth"
    DEATH = "death", "Death"
    MARRIAGE = "marriage", "Marriage"
    MIGRATION = "migration", "Migration"
    MEMORIAL = "memorial", "Memorial"
    MILESTONE = "milestone", "Milestone"
    OTHER = "other", "Other"


class TimelineEvent(models.Model):
    class Meta:
        ordering = ["event_date", "created_date"]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="timeline_events")
    person = models.ForeignKey(
        Person,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="timeline_events",
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    event_date = models.DateField(null=True, blank=True)
    event_type = models.CharField(max_length=20, choices=EventType.choices, default=EventType.OTHER)

    def __str__(self) -> str:
        return self.title

    def clean(self) -> None:
        if self.person and self.person.family_id != self.family_id:
            raise ValidationError({"person": "Person must belong to this family."})
