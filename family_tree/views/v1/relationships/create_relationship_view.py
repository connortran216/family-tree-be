from django.http import HttpRequest

from family_tree.auth import require_family_write_access
from family_tree.models import Relationship
from family_tree.services import create_relationship
from family_tree.views.response_schemas import BadRequestResponse, ConflictResponse, ErrorResponse
from family_tree.views.v1.relationships.router import relationships_router
from family_tree.views.v1.relationships.schemas import RelationshipCreateInput, RelationshipSchema


@relationships_router.post(
    "/create/",
    response={
        201: RelationshipSchema,
        400: BadRequestResponse,
        401: ErrorResponse,
        403: ErrorResponse,
        409: ConflictResponse,
    },
)
def create_relationship_view(
    request: HttpRequest,
    payload: RelationshipCreateInput,
) -> tuple[int, Relationship]:
    require_family_write_access(request, payload.family_id)
    relationship = create_relationship(
        family_id=payload.family_id,
        from_person_id=payload.from_person_id,
        to_person_id=payload.to_person_id,
        relationship_type=payload.relationship_type,
        start_date=payload.start_date,
        end_date=payload.end_date,
        notes=payload.notes,
    )
    return 201, relationship
