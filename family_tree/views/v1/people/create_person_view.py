from django.http import HttpRequest

from family_tree.auth import require_family_write_access
from family_tree.models import Person
from family_tree.services import calculate_generation_map, create_person
from family_tree.views.response_schemas import BadRequestResponse, ConflictResponse, ErrorResponse
from family_tree.views.schema_utils import schema_dump
from family_tree.views.v1.people.router import people_router
from family_tree.views.v1.people.schemas import PersonCreateInput, PersonSchema


@people_router.post(
    "/create/",
    response={
        201: PersonSchema,
        400: BadRequestResponse,
        401: ErrorResponse,
        403: ErrorResponse,
        409: ConflictResponse,
    },
)
def create_person_view(request: HttpRequest, payload: PersonCreateInput) -> tuple[int, Person]:
    require_family_write_access(request, payload.family_id)
    person_data = schema_dump(
        payload,
        exclude={"family_id", "related_person_id", "relationship_to_related_person"},
    )
    connection_data = schema_dump(
        payload,
        exclude={
            "family_id",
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
            "notes",
        },
    )
    person = create_person(
        family_id=payload.family_id,
        person_data=person_data,
        connection_data=connection_data,
    )
    person.calculated_generation = calculate_generation_map(person.family).get(person.id)
    return 201, person
