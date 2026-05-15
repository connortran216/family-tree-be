import uuid

from django.core.exceptions import ValidationError
from django.db import models


class Family(models.Model):
    class Meta:
        verbose_name_plural = "families"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    root_person = models.ForeignKey(
        "family_tree.Person",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="rooted_families",
    )
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        if self.root_person and self.root_person.family_id != self.id:
            raise ValidationError({"root_person": "Root person must belong to this family."})
