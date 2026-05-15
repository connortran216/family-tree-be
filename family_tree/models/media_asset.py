import uuid

from django.core.exceptions import ValidationError
from django.db import models

from family_tree.models.family import Family
from family_tree.models.person import Person


class MediaType(models.TextChoices):
    PHOTO = "photo", "Photo"
    DOCUMENT = "document", "Document"
    ARTIFACT = "artifact", "Artifact"
    VIDEO = "video", "Video"
    AUDIO = "audio", "Audio"
    OTHER = "other", "Other"


class MediaAsset(models.Model):
    class Meta:
        ordering = ["-captured_date", "-created_date"]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="media_assets")
    person = models.ForeignKey(
        Person,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="media_assets",
    )
    media_type = models.CharField(max_length=20, choices=MediaType.choices)
    title = models.CharField(max_length=255)
    file_url = models.URLField()
    description = models.TextField(blank=True)
    captured_date = models.DateField(null=True, blank=True)

    def __str__(self) -> str:
        return self.title

    def clean(self) -> None:
        if self.person and self.person.family_id != self.family_id:
            raise ValidationError({"person": "Person must belong to this family."})
