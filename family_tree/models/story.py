import uuid

from django.core.exceptions import ValidationError
from django.db import models

from family_tree.models.family import Family
from family_tree.models.person import Person


class Visibility(models.TextChoices):
    PUBLIC = "public", "Public"
    PRIVATE = "private", "Private"


class Story(models.Model):
    class Meta:
        verbose_name_plural = "stories"
        ordering = ["title"]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="stories")
    person = models.ForeignKey(
        Person,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="stories",
    )
    title = models.CharField(max_length=255)
    content = models.TextField()
    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PUBLIC,
    )

    def __str__(self) -> str:
        return self.title

    def clean(self) -> None:
        if self.person and self.person.family_id != self.family_id:
            raise ValidationError({"person": "Person must belong to this family."})
