from uuid import UUID

from django.http import HttpRequest

from family_tree.models import Family, Person
from family_tree.services import build_tree_payload
from family_tree.views.v1.families.router import family_router
from family_tree.views.v1.families.schemas import FamilyTreeSchema


@family_router.get("/tree/id-{family_id}/", response=FamilyTreeSchema)
def get_family_tree(request: HttpRequest, family_id: UUID) -> dict:
    family = Family.objects.select_related("root_person").get(id=family_id)
    tree_payload = build_tree_payload(family)
    generation_by_person_id = tree_payload["generation_by_person_id"]

    for person in tree_payload["people"]:
        if isinstance(person, Person):
            person.calculated_generation = generation_by_person_id.get(person.id)

    return tree_payload
