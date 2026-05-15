from datetime import date
from uuid import UUID

from ninja import ModelSchema, Schema

from family_tree.models import Relationship, RelationshipType


class RelationshipCreateInput(Schema):
    family_id: UUID
    from_person_id: UUID
    to_person_id: UUID
    relationship_type: RelationshipType
    start_date: date | None = None
    end_date: date | None = None
    notes: str = ""


class DeleteRelationshipResponse(Schema):
    id: UUID
    deleted: bool


class RelationshipSchema(ModelSchema):
    family_id: UUID
    from_person_id: UUID
    to_person_id: UUID

    class Meta:
        model = Relationship
        fields = [
            "id",
            "relationship_type",
            "start_date",
            "end_date",
            "notes",
            "is_deleted",
            "deleted_date",
            "created_date",
        ]
