from uuid import UUID

from ninja import ModelSchema

from family_tree.models import TimelineEvent


class TimelineEventSchema(ModelSchema):
    family_id: UUID
    person_id: UUID | None = None

    class Meta:
        model = TimelineEvent
        fields = [
            "id",
            "title",
            "description",
            "event_date",
            "event_type",
            "created_date",
        ]
