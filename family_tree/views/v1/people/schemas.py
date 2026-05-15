from datetime import date
from uuid import UUID

from ninja import ModelSchema, Schema

from family_tree.models import FamilySide, Gender, Person


class PersonBaseInput(Schema):
    full_name: str
    display_name: str = ""
    gender: Gender = Gender.UNKNOWN
    family_side: FamilySide = FamilySide.UNKNOWN
    birth_date: date | None = None
    death_date: date | None = None
    generation: int | None = None
    branch_name: str = ""
    biography: str = ""
    avatar_url: str = ""
    is_placeholder: bool = False
    notes: str = ""


class PersonCreateInput(PersonBaseInput):
    family_id: UUID
    related_person_id: UUID | None = None
    relationship_to_related_person: str | None = None


class PersonUpdateInput(Schema):
    full_name: str | None = None
    display_name: str | None = None
    gender: Gender | None = None
    family_side: FamilySide | None = None
    birth_date: date | None = None
    death_date: date | None = None
    generation: int | None = None
    branch_name: str | None = None
    biography: str | None = None
    avatar_url: str | None = None
    is_placeholder: bool | None = None
    notes: str | None = None


class DeletePersonResponse(Schema):
    id: UUID
    deleted: bool


class PersonSearchResultSchema(Schema):
    id: UUID
    full_name: str
    display_name: str
    gender: str
    family_side: str
    generation: int | None = None
    calculated_generation: int | None = None
    branch_name: str
    avatar_url: str


class PersonSchema(ModelSchema):
    family_id: UUID
    calculated_generation: int | None = None

    class Meta:
        model = Person
        fields = [
            "id",
            "full_name",
            "display_name",
            "gender",
            "family_side",
            "birth_date",
            "death_date",
            "generation",
            "branch_name",
            "biography",
            "avatar_url",
            "is_placeholder",
            "is_deleted",
            "deleted_date",
            "notes",
            "created_date",
            "updated_date",
        ]
