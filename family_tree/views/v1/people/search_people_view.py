from uuid import UUID

from django.db.models import Q
from django.http import HttpRequest

from family_tree.auth import require_family_write_access
from family_tree.models import Person
from family_tree.services import calculate_generation_map, get_family_or_404
from family_tree.views.v1.people.router import people_router
from family_tree.views.v1.people.schemas import PersonSearchResultSchema


@people_router.get("/search/id-{family_id}/", response=list[PersonSearchResultSchema])
def search_people(
    request: HttpRequest,
    family_id: UUID,
    q: str = "",
    limit: int = 10,
) -> list[Person]:
    require_family_write_access(request, family_id)
    family = get_family_or_404(family_id)
    generation_by_person_id = calculate_generation_map(family)

    people_query = Person.objects.filter(family=family, is_deleted=False)
    if q:
        people_query = people_query.filter(
            Q(full_name__icontains=q)
            | Q(display_name__icontains=q)
            | Q(branch_name__icontains=q)
        )

    people = list(people_query.order_by("full_name")[: min(max(limit, 1), 50)])
    for person in people:
        person.calculated_generation = generation_by_person_id.get(person.id)

    return people
