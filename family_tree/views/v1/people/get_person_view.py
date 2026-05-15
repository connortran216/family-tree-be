from uuid import UUID

from django.http import HttpRequest

from family_tree.models import Person
from family_tree.services import calculate_generation_map, get_person_or_404
from family_tree.views.v1.people.router import people_router
from family_tree.views.v1.people.schemas import PersonSchema


@people_router.get("/get/id-{person_id}/", response=PersonSchema)
def get_person(request: HttpRequest, person_id: UUID) -> Person:
    person = get_person_or_404(person_id)
    generation_by_person_id = calculate_generation_map(person.family)
    person.calculated_generation = generation_by_person_id.get(person.id)
    return person
