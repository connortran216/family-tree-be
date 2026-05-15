from uuid import UUID

from django.http import HttpRequest

from family_tree.models import FamilySide
from family_tree.services import calculate_generation_map, get_family_or_404, get_family_people
from family_tree.views.v1.families.router import family_router
from family_tree.views.v1.families.schemas import FamilyFilterOptionsSchema


@family_router.get("/filter-options/id-{family_id}/", response=FamilyFilterOptionsSchema)
def get_family_filter_options(request: HttpRequest, family_id: UUID) -> FamilyFilterOptionsSchema:
    family = get_family_or_404(family_id)
    generation_by_person_id = calculate_generation_map(family)
    people = list(get_family_people(family))
    generations = {
        generation
        for person in people
        if (generation := generation_by_person_id.get(person.id) or person.generation) is not None
    }
    branch_names = {person.branch_name for person in people if person.branch_name}

    return FamilyFilterOptionsSchema(
        generations=sorted(generations),
        branch_names=sorted(branch_names),
        family_sides=[choice.value for choice in FamilySide],
    )
