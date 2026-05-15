from uuid import UUID

from django.http import HttpRequest

from family_tree.auth import require_family_write_access
from family_tree.services import get_person_or_404, soft_delete_person
from family_tree.views.response_schemas import ErrorResponse, NotFoundResponse
from family_tree.views.v1.people.router import people_router
from family_tree.views.v1.people.schemas import DeletePersonResponse


@people_router.delete(
    "/delete/id-{person_id}/",
    response={
        200: DeletePersonResponse,
        401: ErrorResponse,
        403: ErrorResponse,
        404: NotFoundResponse,
    },
)
def delete_person_view(request: HttpRequest, person_id: UUID) -> DeletePersonResponse:
    person = get_person_or_404(person_id)
    require_family_write_access(request, person.family_id)
    soft_delete_person(person)
    return DeletePersonResponse(id=person.id, deleted=True)
