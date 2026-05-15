import uuid

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone

from family_tree.models.family import Family
from family_tree.models.person import Person


class RelationshipType(models.TextChoices):
    PARENT_CHILD = "parent_child", "Parent child"
    SPOUSE = "spouse", "Spouse"
    ADOPTIVE_PARENT_CHILD = "adoptive_parent_child", "Adoptive parent child"
    GUARDIAN = "guardian", "Guardian"
    SIBLING_OVERRIDE = "sibling_override", "Sibling override"


class Relationship(models.Model):
    class Meta:
        ordering = ["family_id", "relationship_type", "created_date"]
        constraints = [
            models.CheckConstraint(
                check=~Q(from_person=models.F("to_person")),
                name="relationship_no_self_reference",
            ),
            models.UniqueConstraint(
                fields=["family", "from_person", "to_person", "relationship_type"],
                condition=Q(is_deleted=False),
                name="unique_relationship_direction",
            ),
        ]
        indexes = [
            models.Index(
                fields=["family", "relationship_type"],
                name="family_tree_family__d02395_idx",
            ),
            models.Index(
                fields=["from_person", "relationship_type"],
                name="family_tree_from_pe_4451b4_idx",
            ),
            models.Index(
                fields=["to_person", "relationship_type"],
                name="family_tree_to_pers_9c9c4a_idx",
            ),
        ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="relationships")
    from_person = models.ForeignKey(
        Person,
        on_delete=models.CASCADE,
        related_name="relationships_from",
    )
    to_person = models.ForeignKey(
        Person,
        on_delete=models.CASCADE,
        related_name="relationships_to",
    )
    relationship_type = models.CharField(max_length=40, choices=RelationshipType.choices)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False)
    deleted_date = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.from_person} -> {self.to_person} ({self.relationship_type})"

    def soft_delete(self) -> None:
        if self.is_deleted:
            return

        self.is_deleted = True
        self.deleted_date = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_date", "updated_date"])

    def clean(self) -> None:
        if self.from_person_id == self.to_person_id:
            raise ValidationError("A relationship cannot point to the same person.")

        if self.from_person.family_id != self.family_id:
            raise ValidationError({"from_person": "From person must belong to this family."})

        if self.to_person.family_id != self.family_id:
            raise ValidationError({"to_person": "To person must belong to this family."})
