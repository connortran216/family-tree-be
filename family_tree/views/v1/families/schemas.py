from uuid import UUID

from ninja import ModelSchema, Schema

from family_tree.models import Family
from family_tree.views.v1.people.schemas import PersonSchema
from family_tree.views.v1.relationships.schemas import RelationshipSchema


class FamilySchema(ModelSchema):
    root_person_id: UUID | None = None

    class Meta:
        model = Family
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "created_date",
            "updated_date",
        ]


class FamilyTreeSchema(Schema):
    family: FamilySchema
    people: list[PersonSchema]
    relationships: list[RelationshipSchema]


class FamilyFilterOptionsSchema(Schema):
    generations: list[int]
    branch_names: list[str]
    family_sides: list[str]
