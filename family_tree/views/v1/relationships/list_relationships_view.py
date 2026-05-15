from uuid import UUID

from django.db.models import Q
from django.http import HttpRequest

from family_tree.auth import require_family_write_access
from family_tree.models import Relationship
from family_tree.services import get_person_or_404
from family_tree.views.response_schemas import ErrorResponse, NotFoundResponse
from family_tree.views.v1.relationships.router import relationships_router
from family_tree.views.v1.relationships.schemas import RelationshipSchema


@relationships_router.get(
    "/list/id-{person_id}/",
    response={
        200: list[RelationshipSchema],
        401: ErrorResponse,
        403: ErrorResponse,
        404: NotFoundResponse,
    },
)
def list_relationships(request: HttpRequest, person_id: UUID) -> list[Relationship]:
    person = get_person_or_404(person_id)
    require_family_write_access(request, person.family_id)
    return list(
        Relationship.objects.select_related("from_person", "to_person")
        .filter(
            Q(from_person=person) | Q(to_person=person),
            family=person.family,
            is_deleted=False,
            from_person__is_deleted=False,
            to_person__is_deleted=False,
        )
        .order_by("relationship_type", "created_date")
    )
