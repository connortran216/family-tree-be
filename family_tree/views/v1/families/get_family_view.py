from uuid import UUID

from django.http import HttpRequest

from family_tree.models import Family
from family_tree.views.v1.families.router import family_router
from family_tree.views.v1.families.schemas import FamilySchema


@family_router.get("/get/id-{family_id}/", response=FamilySchema)
def get_family(request: HttpRequest, family_id: UUID) -> Family:
    return Family.objects.get(id=family_id)
