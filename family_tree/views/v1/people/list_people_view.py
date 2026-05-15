from uuid import UUID

from django.http import HttpRequest

from family_tree.models import Family, Person
from family_tree.services import calculate_generation_map, get_family_people
from family_tree.views.v1.people.router import people_router
from family_tree.views.v1.people.schemas import PersonSchema


@people_router.get("/list/id-{family_id}/", response=list[PersonSchema])
def list_people(request: HttpRequest, family_id: UUID) -> list[Person]:
    family = Family.objects.get(id=family_id)
    generation_by_person_id = calculate_generation_map(family)
    people = list(get_family_people(family))

    for person in people:
        person.calculated_generation = generation_by_person_id.get(person.id)

    return people
