from uuid import UUID

from django.http import HttpRequest

from family_tree.auth import require_family_write_access
from family_tree.services import get_relationship_or_404
from family_tree.views.response_schemas import ErrorResponse, NotFoundResponse
from family_tree.views.v1.relationships.router import relationships_router
from family_tree.views.v1.relationships.schemas import DeleteRelationshipResponse


@relationships_router.delete(
    "/delete/id-{relationship_id}/",
    response={
        200: DeleteRelationshipResponse,
        401: ErrorResponse,
        403: ErrorResponse,
        404: NotFoundResponse,
    },
)
def delete_relationship_view(
    request: HttpRequest,
    relationship_id: UUID,
) -> DeleteRelationshipResponse:
    relationship = get_relationship_or_404(relationship_id)
    require_family_write_access(request, relationship.family_id)
    relationship.soft_delete()
    return DeleteRelationshipResponse(id=relationship.id, deleted=True)
