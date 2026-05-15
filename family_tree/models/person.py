import uuid

from django.db import models
from django.utils import timezone

from family_tree.models.family import Family


class Gender(models.TextChoices):
    MALE = "male", "Male"
    FEMALE = "female", "Female"
    OTHER = "other", "Other"
    UNKNOWN = "unknown", "Unknown"


class FamilySide(models.TextChoices):
    DAD = "dad", "Dad side"
    MOM = "mom", "Mom side"
    BOTH = "both", "Both"
    UNKNOWN = "unknown", "Unknown"


class Person(models.Model):
    class Meta:
        ordering = ["family_id", "full_name"]
        indexes = [
            models.Index(
                fields=["family", "family_side"],
                name="family_tree_family__1ba8f4_idx",
            ),
            models.Index(
                fields=["family", "generation"],
                name="family_tree_family__c2d66d_idx",
            ),
            models.Index(
                fields=["family", "branch_name"],
                name="family_tree_family__7687f7_idx",
            ),
        ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="people")
    full_name = models.CharField(max_length=255)
    display_name = models.CharField(max_length=255, blank=True)
    gender = models.CharField(
        max_length=20,
        choices=Gender.choices,
        default=Gender.UNKNOWN,
    )
    family_side = models.CharField(
        max_length=20,
        choices=FamilySide.choices,
        default=FamilySide.UNKNOWN,
    )
    birth_date = models.DateField(null=True, blank=True)
    death_date = models.DateField(null=True, blank=True)
    generation = models.PositiveIntegerField(null=True, blank=True)
    branch_name = models.CharField(max_length=255, blank=True)
    biography = models.TextField(blank=True)
    avatar_url = models.URLField(blank=True)
    is_placeholder = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    deleted_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.display_name or self.full_name

    def soft_delete(self) -> None:
        if self.is_deleted:
            return

        self.is_deleted = True
        self.deleted_date = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_date", "updated_date"])
