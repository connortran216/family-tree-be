from uuid import UUID

from django.db.models import Q, QuerySet
from django.http import HttpRequest

from family_tree.models import Story, Visibility
from family_tree.views.v1.stories.router import stories_router
from family_tree.views.v1.stories.schemas import StorySchema


@stories_router.get("/list/id-{family_id}/", response=list[StorySchema])
def list_stories(request: HttpRequest, family_id: UUID) -> QuerySet[Story]:
    return Story.objects.filter(family_id=family_id, visibility=Visibility.PUBLIC).filter(
        Q(person__isnull=True) | Q(person__is_deleted=False)
    ).order_by("title")
