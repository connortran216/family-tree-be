from uuid import UUID

from django.http import HttpRequest

from family_tree.auth import require_family_write_access
from family_tree.models import Person
from family_tree.services import calculate_generation_map, get_family_or_404, get_family_people
from family_tree.views.v1.people.router import people_router
from family_tree.views.v1.people.schemas import PersonSchema


@people_router.get("/manage-list/id-{family_id}/", response=list[PersonSchema])
def manage_list_people(request: HttpRequest, family_id: UUID) -> list[Person]:
    require_family_write_access(request, family_id)
    family = get_family_or_404(family_id)
    generation_by_person_id = calculate_generation_map(family)
    people = list(get_family_people(family))

    for person in people:
        person.calculated_generation = generation_by_person_id.get(person.id)

    return people
