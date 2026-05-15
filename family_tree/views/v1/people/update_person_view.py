from uuid import UUID

from django.http import HttpRequest

from family_tree.auth import require_family_write_access
from family_tree.models import Person
from family_tree.services import calculate_generation_map, get_person_or_404, update_person
from family_tree.views.response_schemas import BadRequestResponse, ErrorResponse, NotFoundResponse
from family_tree.views.schema_utils import schema_dump
from family_tree.views.v1.people.router import people_router
from family_tree.views.v1.people.schemas import PersonSchema, PersonUpdateInput


@people_router.patch(
    "/update/id-{person_id}/",
    response={
        200: PersonSchema,
        400: BadRequestResponse,
        401: ErrorResponse,
        403: ErrorResponse,
        404: NotFoundResponse,
    },
)
def update_person_view(request: HttpRequest, person_id: UUID, payload: PersonUpdateInput) -> Person:
    person = get_person_or_404(person_id)
    require_family_write_access(request, person.family_id)
    person = update_person(person=person, person_data=schema_dump(payload, exclude_unset=True))
    person.calculated_generation = calculate_generation_map(person.family).get(person.id)
    return person
