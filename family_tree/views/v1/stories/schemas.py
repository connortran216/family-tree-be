from uuid import UUID

from ninja import ModelSchema

from family_tree.models import Story


class StorySchema(ModelSchema):
    family_id: UUID
    person_id: UUID | None = None

    class Meta:
        model = Story
        fields = [
            "id",
            "title",
            "content",
            "visibility",
            "created_date",
            "updated_date",
        ]
