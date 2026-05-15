import uuid

from django.conf import settings
from django.db import models

from family_tree.models.family import Family


class Role(models.TextChoices):
    OWNER = "owner", "Owner"
    ADMIN = "admin", "Admin"
    EDITOR = "editor", "Editor"
    VIEWER = "viewer", "Viewer"


class FamilyMemberRole(models.Model):
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["family", "user"], name="unique_family_user_role"),
        ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name="member_roles")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="family_roles",
    )
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.VIEWER)

    def __str__(self) -> str:
        return f"{self.user} - {self.family} ({self.role})"
