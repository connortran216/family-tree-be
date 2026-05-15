from django.db.models import QuerySet
from django.http import HttpRequest

from family_tree.models import Family
from family_tree.views.v1.families.router import family_router
from family_tree.views.v1.families.schemas import FamilySchema


@family_router.get("/list/", response=list[FamilySchema])
def list_families(request: HttpRequest) -> QuerySet[Family]:
    return Family.objects.all().order_by("name")
